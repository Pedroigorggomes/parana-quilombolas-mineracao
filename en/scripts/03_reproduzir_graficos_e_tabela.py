"""Portable reproduction of the charts (cycles, claims by year of filing, pressure on localities) and Table 1.

English edition: labels, comments and messages in English. Adapted from the
authors' analytical scripts; locality order and thresholds follow the article.
The CSV outputs support checking. Data are read from the package root (../../dados).
"""
from argparse import ArgumentParser
from collections import Counter
import csv
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path
import sqlite3
import statistics

import matplotlib as mpl
mpl.use("Agg")
from matplotlib import pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.ticker import FuncFormatter, MultipleLocator
from matplotlib.patches import Patch
import numpy as np

ACERVO = Path(__file__).resolve().parents[2]  # package root (scripts live in en/scripts)



INK = "#1c3037"
MUTED = "#455861"
GRID = "#d9e1e3"
BLUE = "#17658f"
ORANGE = "#ad542e"
GREY = "#657881"
GREEN = "#32734e"
PORTRAIT_WIDTH = 158 / 25.4

STYLE_GRAFICOS = {
    "font.family": "DejaVu Sans", "font.size": 8.3, "axes.edgecolor": GREY,
    "axes.labelcolor": INK, "axes.titlecolor": INK, "axes.titlesize": 9,
    "ytick.color": MUTED, "xtick.color": MUTED, "text.color": INK,
    "axes.spines.top": False, "axes.spines.right": False, "axes.linewidth": .65,
    "axes.axisbelow": True, "pdf.fonttype": 42, "savefig.facecolor": "white",
}

SUBSTANCES = {
    "Gold & precious metals": ("#bd8617", {"OURO", "MINÉRIO DE OURO", "PRATA", "DIAMANTE"}),
    "Ferrous & base metals": ("#b2513c", {
        "MINÉRIO DE FERRO", "FERRO", "MINÉRIO DE MANGANÊS", "MANGANÊS", "MINÉRIO DE COBRE",
        "COBRE", "MINÉRIO DE CHUMBO", "MINÉRIO DE ZINCO", "ZINCO", "MINÉRIO DE NÍQUEL", "NÍQUEL", "CÁDMIO",
    }),
    "Agrominerals": ("#55864c", {"FOSFATO", "CALCÁRIO", "CALCÁRIO DOLOMÍTICO", "CALCÁRIO CALCÍTICO", "DOLOMITA", "DOLOMITO"}),
    "Critical & strategic": ("#72529b", {
        "TERRAS RARAS", "MINÉRIO DE LÍTIO", "CASSITERITA", "MINÉRIO DE ESTANHO", "MINÉRIO DE TÂNTALO", "TÂNTALO",
    }),
    "Construction & other": ("#89959b", set()),
}


def format_axis(axis, *, horizontal=False, labelsize=7.4):
    code = "x" if horizontal else "y"
    axis.grid(axis=code, color=GRID, linewidth=.6)
    renderer = axis.xaxis if horizontal else axis.yaxis
    renderer.set_major_formatter(FuncFormatter(lambda n, _: f"{n:g}"))
    axis.tick_params(axis="both", length=2.5, width=.65, labelsize=labelsize)


def save(fig, output, name):
    fig.savefig(output / f"{name}.png", dpi=300, facecolor="white")
    fig.savefig(output / f"{name}.pdf", facecolor="white")
    plt.close(fig)


def periodization(output):
    periods = [
        ("Colonial gold", "From 1734", 1734, 1800, "#956213"),
        ("Cattle and quilombo formation", "Since the late 18th century", 1780, 1950, "#276d67"),
        ("Agricultural frontier", "Since the mid-20th century", 1950, 2026, "#a24d35"),
        ("Critical minerals", "Since 2010", 2010, 2026, "#28547d"),
    ]
    fig, ax = plt.subplots(figsize=(PORTRAIT_WIDTH, 53 / 25.4))
    fig.subplots_adjust(left=.327, right=.970, top=.855, bottom=.235)
    ax.set(xlim=(1730, 2028), ylim=(3.52, -.57), yticks=[],
           xticks=(1750, 1800, 1850, 1900, 1950, 2000, 2026))
    ax.spines["left"].set_visible(False)
    ax.tick_params(axis="x", length=2.5, color=GREY, labelsize=8.4)
    ax.grid(axis="x", color=GRID, linewidth=.7)
    ax.set_title("Periods of predominance or expansion", loc="left", fontsize=9, fontweight="bold", pad=7)
    for y, (label, subtitle, start, end, color) in enumerate(periods):
        ax.hlines(y, 1730, 2026, color=GRID, lw=.65, zorder=1)
        ax.barh(y, end - start, left=start, color=color, height=.25, zorder=3)
        if label == "Cattle and quilombo formation":
            ax.hlines(y, end, 2026, color=color, lw=1.4, ls=(0, (3.3, 2.4)), zorder=3)
        ax.text(-.487, y - .17, label, transform=ax.get_yaxis_transform(), va="center",
                fontsize=8.8, fontweight="bold")
        ax.text(-.487, y + .175, subtitle, transform=ax.get_yaxis_transform(), va="center",
                fontsize=8.4, color="#455861")
    guide = Line2D([], [], color="#276d67", lw=1.4, ls=(0, (3.3, 2.4)),
                   label="Practices continuing after the period of predominance")
    fig.legend(handles=[guide], loc="lower left", bbox_to_anchor=(.315, .014), fontsize=8.2,
               frameon=False, handlelength=2.3)
    save(fig, output, "figura_02_ciclos")


def mineral_protocols(gpkg, output):
    lookup = {s: group for group, (_, names) in SUBSTANCES.items() for s in names}
    with sqlite3.connect(gpkg.resolve().as_uri() + "?mode=ro", uri=True) as db:
        rows = db.execute("SELECT ANO, SUBS FROM ana_to_anm_processos").fetchall()

    groups = Counter((year, lookup.get((substance or "").upper(), "Construction & other"))
                     for year, substance in rows)
    years = np.arange(2003, 2027)
    totals = np.array([sum(groups[year, key] for key in SUBSTANCES) for year in years])
    assert len(rows) == 992 and sum(totals) == 967
    assert sum(n for (_, group), n in groups.items() if group == "Critical & strategic") == 63
    assert {year: totals[year - 2003] for year in (2018, 2021, 2022, 2024, 2026)} == {
        2018: 83, 2021: 102, 2022: 117, 2024: 104, 2026: 34,
    }

    fig, ax = plt.subplots(figsize=(6.14, 3.25))
    fig.subplots_adjust(left=.105, right=.985, bottom=.29, top=.97)
    bottom = np.zeros(len(years))
    for group, (color, _) in SUBSTANCES.items():
        values = [groups[year, group] for year in years]
        bars = ax.bar(years, values, bottom=bottom, width=.76, color=color,
                      edgecolor="white", linewidth=.25, label=group)
        bars[-1].set_hatch("///")
        bottom += values
    for year in (2018, 2021, 2022, 2024, 2026):
        ax.text(year, totals[year - 2003] + 2.5, str(totals[year - 2003]),
                ha="center", va="bottom", fontsize=7.5)
    ax.set(xlim=(2002.4, 2026.6), ylim=(0, 129),
           xticks=(2003, 2006, 2009, 2012, 2015, 2018, 2021, 2024, 2026),
           xlabel="Year of filing", ylabel="Active mining claims")
    ax.yaxis.set_major_locator(MultipleLocator(25))
    format_axis(ax)
    ax.legend(loc="upper center", bbox_to_anchor=(.50, -.235), ncol=3,
              fontsize=7.1, frameon=False, columnspacing=1.15, handlelength=1.15)
    save(fig, output, "figura_05_protocolos")
    with (output / "figura_05_protocolos.csv").open("w", encoding="utf-8", newline="") as out:
        writer = csv.writer(out)
        writer.writerow(["ano", "classe", "processos"])
        writer.writerows((int(year), key, groups[year, key]) for year in years for key in SUBSTANCES)


INK = "#172d38"
MUTED = "#445b67"
TEAL = "#176474"
ORANGE = "#a44a1b"
LIGHT = "#e9f1f1"
STYLE_PRESSAO = {"font.family": "DejaVu Sans", "font.size": 10, "text.color": INK,
                     "axes.labelcolor": INK, "xtick.color": MUTED, "ytick.color": INK}


def load(data, name):
    with (data / name).open(encoding="utf-8-sig", newline="") as source:
        return list(csv.DictReader(source))


def plot_style(ax):
    for spine in ax.spines.values():
        spine.set_visible(False)
    ax.tick_params(axis="both", length=0)
    ax.set_axisbelow(True)
    ax.xaxis.grid(color="#dce6e9", lw=0.7)


def locations(data):
    points = load(data, "localidades_distancias.csv")
    counts = load(data, "localidades_10km.csv")
    assert len(points) == len(counts) == 18
    assert len({p["cd_lq"] for p in points}) == 18
    # The second CSV lost CD_LQ. Its row order is recovered by the stable names
    # and municipio, then independently checked against both common counts.
    name_fixes = {"TAQUARUÃ‡U": "TAQUARUÇU", "VÃƒO DO MOLEQUE": "VÃO DO MOLEQUE",
                  "MATÃ•ES": "MATÕES", "ÃGUA BRANCA": "ÁGUA BRANCA",
                  "ParanÃ£": "Paranã", "ConceiÃ§Ã£o do Tocantins": "Conceição do Tocantins"}
    index = {}
    for row in counts:
        keys = (name_fixes.get(row["municipio"], row["municipio"]),
                name_fixes.get(row["localidade"], row["localidade"]).casefold(),
                row["territorio"], row["dentro_n"], row["ate5km_n"])
        assert keys not in index, keys
        index[keys] = int(row["ate10km_n"])
    for point in points:
        key = (point["municipio"], point["localidade"].casefold(), point["territorio"],
               point["dentro_n"], point["ate5km_n"])
        point["ate10km_n"] = index.pop(key)
    assert not index
    assert sum(int(p["dentro_n"]) > 0 for p in points) == 14
    assert sum(int(p["ate5km_n"]) > 0 for p in points) == 18
    assert statistics.median(p["ate10km_n"] for p in points) == 14
    assert min(p["ate10km_n"] for p in points) == 7
    assert max(p["ate10km_n"] for p in points) == 28
    return points


def figure_pressure(points, output):
    fig, ax = plt.subplots(figsize=(6.65, 6.35))
    fig.subplots_adjust(left=.51, right=.97, bottom=.17, top=.97)
    municipalities = ("Arraias", "Conceição do Tocantins", "Novo Alegre", "Paranã")
    labels, positions, y = [], [], 0
    for municipality in municipalities:
        rows = sorted((p for p in points if p["municipio"] == municipality),
                      key=lambda p: (p["localidade"].casefold(), p["cd_lq"]))
        ax.text(-.025, y, municipality, transform=ax.get_yaxis_transform(),
                ha="right", va="center", fontweight="bold", fontsize=9.2)
        y += 1
        for p in rows:
            name = p["localidade"]
            if name.startswith("Fazenda Lagoa"):
                name = "Lagoa dos Patos e Faz. Kaágados"
            if name == "Kalunga do Mimoso":
                name += " " + p["cd_lq"][-4:]
            positions.append(y)
            labels.append(name)
            n5, n10 = int(p["ate5km_n"]), p["ate10km_n"]
            ax.barh(y, n10, height=.62, color="#bad2da")
            ax.barh(y, n5, height=.62, color=TEAL)
            if int(p["dentro_n"]):
                ax.scatter(-1.15, y, s=21, marker="D", color=ORANGE, zorder=4)
            y += 1
        y += .30
    ax.set_yticks(positions, labels=labels, fontsize=8.3)
    ax.tick_params(axis="y", pad=10)
    ax.set_ylim(y-.42, -.75)
    ax.set_xlim(-1.9, 30)
    ax.set_xticks(range(0, 31, 5))
    ax.set_xlabel("Active mining claims", labelpad=6)
    plot_style(ax)
    handles = [Patch(facecolor=TEAL, label="Within 5 km"), Patch(facecolor="#bad2da", label="Within 10 km"),
               Line2D([], [], color=ORANGE, marker="D", linestyle="", label="Point inside a claim")]
    fig.legend(handles=handles, loc="lower center", bbox_to_anchor=(.5, .022), ncol=3,
               frameon=False, fontsize=9)
    fig.savefig(output / "figura_07_pressao_localidades.png", dpi=240, facecolor="white")
    fig.savefig(output / "figura_07_pressao_localidades.pdf", facecolor="white")
    plt.close(fig)
    fields = ["cd_lq", "localidade", "municipio", "dentro_n", "ate5km_n", "ate10km_n"]
    with (output / "figura_07_pressao_localidades.csv").open("w", encoding="utf-8", newline="") as out:
        writer = csv.DictWriter(out, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(points)


SITUACOES = (
    ("Research application", ("REQUERIMENTO DE PESQUISA",)),
    ("Authorised research (permit)", ("AUTORIZAÇÃO DE PESQUISA",)),
    ("Post-research and availability", (
        "DIREITO DE REQUERER A LAVRA", "DISPONIBILIDADE", "APTO PARA DISPONIBILIDADE",
    )),
    ("Mining or licence application", (
        "REQUERIMENTO DE LAVRA", "REQUERIMENTO DE LAVRA GARIMPEIRA", "REQUERIMENTO DE LICENCIAMENTO",
    )),
    ("Extraction title", ("CONCESSÃO DE LAVRA", "LAVRA GARIMPEIRA", "LICENCIAMENTO")),
    ("No phase recorded", ("DADO NÃO CADASTRADO",)),
)


def write_table(gpkg, output):
    with sqlite3.connect(gpkg.resolve().as_uri() + "?mode=ro", uri=True) as db:
        rows = db.execute("SELECT FASE, AREA_HA FROM ana_to_anm_processos").fetchall()
    classes = {phase: name for name, phases in SITUACOES for phase in phases}
    counts = Counter()
    areas = {name: Decimal(0) for name, _ in SITUACOES}
    for phase, area in rows:
        if phase not in classes or area is None:
            raise ValueError(f"Claim with unexpected phase or missing area: {phase!r}")
        group = classes[phase]
        counts[group] += 1
        areas[group] += Decimal(str(area))
    n = len(rows)
    assert n == 992 and list(counts[name] for name, _ in SITUACOES) == [101, 609, 138, 66, 75, 3]
    pct = lambda count: (Decimal(100) * count / n).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP)
    rounded = lambda area: int(area.quantize(Decimal("1"), rounding=ROUND_HALF_UP))
    table = [(name, counts[name], pct(counts[name]), rounded(areas[name])) for name, _ in SITUACOES]
    # The published total sums the rounded areas shown in each row.
    # The unrounded sum is 2,158,086.88 ha.
    table.append(("Total", n, Decimal("100.0"), sum(row[3] for row in table)))
    assert [record[3] for record in table] == [196258, 1453850, 417322, 69698, 15086, 5874, 2158088]
    with (output / "tabela_01_situacao_juridica.csv").open("w", encoding="utf-8", newline="") as out:
        writer = csv.writer(out)
        writer.writerow(["situacao_juridica", "processos_n", "processos_pct", "area_bruta_ha"])
        writer.writerows(table)



def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--gpkg", type=Path, default=ACERVO / "dados/vetores/recorte_artigo.gpkg")
    parser.add_argument("--tabelas", type=Path, default=ACERVO / "dados/tabelas")
    parser.add_argument("--saida", type=Path, default=ACERVO / "resultados_reproduzidos" / "en")
    options = parser.parse_args()
    options.saida.mkdir(parents=True, exist_ok=True)
    with plt.rc_context(STYLE_GRAFICOS):
        periodization(options.saida)
        mineral_protocols(options.gpkg, options.saida)
    with plt.rc_context(STYLE_PRESSAO):
        figure_pressure(locations(options.tabelas), options.saida)
    write_table(options.gpkg, options.saida)
    print("Charts (cycles, claims by year, pressure on localities) and Table 1 reproduced.")


if __name__ == "__main__":
    main()
