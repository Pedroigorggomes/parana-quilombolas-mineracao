"""Figures 1-5 of the English article prepared for The Extractive Industries and Society.

These figures classify active mining claims by their association with low-carbon
technologies (Table 2 of the article): direct (IEA, 2021), indirect (secondary
role and Brazilian strategic minerals list) and no identified association.
Map helpers and data loading are shared with 04_reproduzir_mapas.py.

Usage: python scripts/06_figures_exis.py [--saida OUTPUT_FOLDER]
"""

import argparse
import csv
import importlib.util
import statistics
from collections import Counter
from pathlib import Path

import matplotlib as mpl

mpl.use("Agg")

import matplotlib.patheffects as effects
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import BoundaryNorm, ListedColormap, to_rgba
from matplotlib.lines import Line2D
from matplotlib.patches import Patch, Rectangle
from matplotlib.ticker import MultipleLocator

ACERVO = Path(__file__).resolve().parents[2]  # package root (scripts live in en/scripts)
_spec = importlib.util.spec_from_file_location("maps", Path(__file__).with_name("04_reproduzir_mapas.py"))
M = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(M)

DPI = 300
INK = M.INK
MUTED = M.MUTED
BOUNDARY_NOTE = "Map lines delineate study areas and do not necessarily depict accepted national boundaries."

# Classification of declared substances (Table 2 of the article)
LOW_CARBON = {
    "Direct": ("#b03a5b", {
        "MINÉRIO DE MANGANÊS": "Manganese", "MANGANÊS": "Manganese",
        "MINÉRIO DE COBRE": "Copper", "COBRE": "Copper",
        "TERRAS RARAS": "REE",
        "MINÉRIO DE LÍTIO": "Lithium",
        "MINÉRIO DE NÍQUEL": "Nickel and zinc", "NÍQUEL": "Nickel and zinc",
        "MINÉRIO DE ZINCO": "Nickel and zinc", "ZINCO": "Nickel and zinc",
    }),
    "Indirect": ("#e0962a", {
        "MINÉRIO DE FERRO": "Iron", "FERRO": "Iron",
        "CASSITERITA": "Tin", "MINÉRIO DE ESTANHO": "Tin",
        "ILMENITA": "Titanium", "TITÂNIO": "Titanium",
        "MINÉRIO DE TÂNTALO": "Tantalum", "TÂNTALO": "Tantalum",
        "MINÉRIO DE ZIRCÔNIO": "Zirconium",
        "BERILO": "Beryl",
    }),
    "No identified association": ("#b4bcc1", {}),
}
LABEL = {"Direct": "Direct association", "Indirect": "Indirect association",
         "No identified association": "No identified association"}
CLASS_OF = {s: c for c, (_, subs) in LOW_CARBON.items() for s in subs}
MINERAL_OF = {s: m for _, (_, subs) in LOW_CARBON.items() for s, m in subs.items()}
APPLICATION = ("REQUERIMENTO",)

mpl.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "text.color": INK,
                     "pdf.fonttype": 42, "hatch.linewidth": .55})


def classify(proc):
    proc = proc.copy()
    proc["lc"] = proc.SUBS.map(CLASS_OF).fillna("No identified association")
    proc["mineral"] = proc.SUBS.map(MINERAL_OF)
    counts = Counter(proc.lc)
    assert counts == {"Direct": 237, "Indirect": 84, "No identified association": 671}, counts
    return proc


def canvas(size=M.A5):
    return plt.figure(figsize=size, dpi=DPI, facecolor="white")


def footer(fig, lines, y=.062):
    fig.lines.append(Line2D([.025, .975], [y + .013, y + .013], transform=fig.transFigure, color="#a4b2b8", lw=.58))
    fig.text(.025, y, "\n".join(lines), fontsize=8.6, linespacing=1.18, va="top", color=MUTED)


def draw_claims(ax, proc, alpha=.62, zorder=5):
    for cls in ("No identified association", "Indirect", "Direct"):
        colour = LOW_CARBON[cls][0]
        group = proc.loc[proc.lc.eq(cls)]
        M.pol(group, ax, to_rgba(colour, alpha), to_rgba(colour, .85), .3, zorder=zorder)
        zorder += 1


# Figure 1 -------------------------------------------------------------------
def figure1(data):
    fig = canvas()
    proc = data["proc"]
    ax = M.mapa(fig, [.02, .10, .66, .88], data["lim"].bounds, pad=13000)
    M.contorno(ax, data["mun"], "#aab4b8", .45, zorder=2)
    draw_claims(ax, proc, .6)
    M.rios(ax, data["rios"])
    M.contorno(ax, data["tq"], INK, 1.6, zorder=11)
    M.contorno(ax, data["lim"], zorder=10)
    M.pontos(ax, data["loc"], marker="o", facecolors="white", edgecolors=INK, s=22)
    M.norte(ax)
    M.escala(ax, 50)
    M.localizacao(fig, [.70, .67, .27, .25], data["state"], data["lim"])
    counts = Counter(proc.lc)
    items = [M.preenchimento(LOW_CARBON[c][0], f"{LABEL[c]} ({counts[c]})", .6) for c in LOW_CARBON]
    M.legenda(fig, [.70, .12, .28, .47], items + [
        M.simbolo_territorio("Kalunga do Mimoso"),
        M.simbolo_localidade("Quilombola locality (18)"),
        M.linha(M.HIDRO, "Main rivers"),
        M.linha("#aab4b8", "Municipal boundaries", .8),
        M.linha(M.BOUND, "Study area boundary"),
    ], "Active claims by association\nwith low-carbon technologies\n(n = 992)", fontsize=9.2)
    footer(fig, ("SIRGAS 2000 / UTM 23S. Polygons may overlap; direct-class claims are drawn on top.", BOUNDARY_NOTE))
    return fig


# Figure 2 -------------------------------------------------------------------
DIRECT_MINERALS = {"Manganese": "#7a1f3d", "Copper": "#c46b4f", "REE": "#d94f8a", "Lithium": "#3c8dad",
                   "Nickel and zinc": "#9aa5ab"}


def figure2(data):
    proc = data["proc"]
    years = np.arange(2003, 2027)
    assert int((proc.ANO < 2003).sum()) == 25
    fig, (a, b) = plt.subplots(2, 1, figsize=(6.6, 6.2), dpi=DPI, sharex=True,
                               gridspec_kw={"height_ratios": [1.35, 1], "hspace": .32})
    fig.subplots_adjust(left=.10, right=.985, top=.955, bottom=.085)
    bottom = np.zeros(len(years))
    for cls in ("Direct", "Indirect", "No identified association"):
        values = np.array([int(((proc.ANO == y) & proc.lc.eq(cls)).sum()) for y in years])
        bars = a.bar(years, values, bottom=bottom, width=.76, color=LOW_CARBON[cls][0],
                     edgecolor="white", linewidth=.25, label=LABEL[cls])
        bars[-1].set_hatch("///")
        bottom += values
    for y in (2018, 2021, 2022, 2024):
        a.text(y, bottom[y - 2003] + 2, str(int(bottom[y - 2003])), ha="center", va="bottom", fontsize=7.6)
    assert [int(bottom[y - 2003]) for y in (2018, 2021, 2022, 2024)] == [83, 102, 117, 104]
    a.set(ylim=(0, 129), ylabel="Active mining claims")
    a.yaxis.set_major_locator(MultipleLocator(25))
    a.set_title("(a) All active claims, by association with low-carbon technologies", loc="left", fontsize=9.2)
    a.legend(loc="upper left", fontsize=7.6, frameon=False, handlelength=1.1)
    direct = proc.loc[proc.lc.eq("Direct")]
    bottom = np.zeros(len(years))
    for mineral, colour in DIRECT_MINERALS.items():
        values = np.array([int(((direct.ANO == y) & direct.mineral.eq(mineral)).sum()) for y in years])
        bars = b.bar(years, values, bottom=bottom, width=.76, color=colour, edgecolor="white",
                     linewidth=.25, label=mineral)
        bars[-1].set_hatch("///")
        bottom += values
    ree = direct.loc[direct.mineral.eq("REE")]
    assert int((ree.ANO == 2010).sum()) == 14 and int(ree.ANO.between(2022, 2026).sum()) == 16
    b.set(ylim=(0, 42), ylabel="Direct-class claims", xlabel="Year of filing", xlim=(2002.4, 2026.6),
          xticks=(2003, 2006, 2009, 2012, 2015, 2018, 2021, 2024, 2026))
    b.yaxis.set_major_locator(MultipleLocator(10))
    b.set_title("(b) Direct-association claims, by declared substance", loc="left", fontsize=9.2)
    b.legend(loc="upper left", fontsize=7.6, frameon=False, ncol=2, handlelength=1.1)
    for ax in (a, b):
        ax.grid(axis="y", color="#d9e1e3", linewidth=.6)
        ax.set_axisbelow(True)
        for side in ("top", "right"):
            ax.spines[side].set_visible(False)
        ax.tick_params(length=2.5, labelsize=8)
    return fig


# Figure 3 -------------------------------------------------------------------
def figure3(data):
    fig = canvas()
    ax = M.mapa(fig, [.02, .10, .66, .88], data["full"].total_bounds, pad=7000)
    M.pol(data["full"], ax, M.OUTSIDE, "#adb8bb", .43, zorder=1)
    raster, extent, pct = M.raster_transicao(data["lim"])
    assert np.allclose(pct, [64.16, 12.58, 15.49, .01, .05, 1.28, .51, 5.91], atol=.011)
    cmap = ListedColormap([v[0] for v in M.TRANSICOES.values()])
    ax.imshow(raster, extent=extent, interpolation="none", cmap=cmap,
              norm=BoundaryNorm(np.arange(.5, 9.5), cmap.N), zorder=3)
    M.contorno(ax, data["lim"], zorder=5)
    M.contorno(ax, data["tq"], "white", 2.6, zorder=6)
    M.contorno(ax, data["tq"], INK, 1.3, zorder=7)
    M.pontos(ax, data["loc"], marker="o", facecolors="white", edgecolors=INK, s=20)
    M.norte(ax)
    M.escala(ax, 50)
    M.localizacao(fig, [.70, .69, .27, .23], data["state"], data["lim"])
    fig.text(.695, .64, "Change trajectories, 2006–2025", fontsize=9.8, fontweight="bold", va="top")
    y = .595
    for i, (colour, name) in M.TRANSICOES.items():
        fig.patches.append(Rectangle((.696, y - .011), .018, .022, facecolor=colour, edgecolor=colour,
                                     transform=fig.transFigure))
        fig.text(.722, y, name, fontsize=8.9, va="center")
        fig.text(.974, y, f"{pct[i - 1]:,.2f}%", fontsize=8.9, ha="right", va="center")
        y -= .05 if "\n" in name else .039
    handles = [M.simbolo_territorio("Kalunga do Mimoso"), M.simbolo_localidade("Quilombola locality (18)")]
    fig.legend(handles=handles, loc="upper left", bbox_to_anchor=(.69, y + .005), frameon=False, fontsize=8.9,
               handlelength=1.7)
    footer(fig, ("SIRGAS 2000 / UTM 23S. Product resolution 30 m; percentages of the mapped study area.",
                 BOUNDARY_NOTE))
    return fig


# Figure 4 -------------------------------------------------------------------
def locality_rows(data):
    names = {}
    with (ACERVO / "dados/tabelas/localidades_distancias.csv").open(encoding="utf-8-sig") as src:
        for row in csv.DictReader(src):
            names[row["cd_lq"]] = (row["localidade"], row["municipio"], int(row["ate5km_n"]), int(row["dentro_n"]))
    proc, loc = data["proc"], data["loc"]
    sindex = proc.sindex
    rows = []
    for point in loc.itertuples():
        name, municipality, n5_ref, inside_ref = names[point.CD_LQ]
        idx = sindex.query(point.geometry.buffer(5000), predicate="intersects")
        near = proc.iloc[idx]
        near = near.loc[near.distance(point.geometry) <= 5000]
        inside = proc.iloc[sindex.query(point.geometry, predicate="intersects")]
        assert len(near) == n5_ref and len(inside) == inside_ref, (name, len(near), n5_ref)
        rows.append({"cd_lq": point.CD_LQ, "name": name, "municipality": municipality,
                     **{c: int(near.lc.eq(c).sum()) for c in LOW_CARBON},
                     "inside": next((c for c in LOW_CARBON if inside.lc.eq(c).any()), None)})
    within = [sum(r[c] for c in LOW_CARBON) for r in rows]
    assert min(within) == 1 and max(within) == 11 and statistics.median(within) == 6
    assert sum(r["inside"] is not None for r in rows) == 14
    return rows


def figure4(data, output):
    rows = locality_rows(data)
    fig, ax = plt.subplots(figsize=(6.65, 6.5), dpi=DPI)
    fig.subplots_adjust(left=.47, right=.97, bottom=.19, top=.985)
    y, ticks, labels = 0, [], []
    for municipality in ("Arraias", "Conceição do Tocantins", "Novo Alegre", "Paranã"):
        group = sorted((r for r in rows if r["municipality"] == municipality),
                       key=lambda r: (r["name"].casefold(), r["cd_lq"]))
        ax.text(-.03, y, municipality, transform=ax.get_yaxis_transform(), ha="right", va="center",
                fontweight="bold", fontsize=9)
        y += 1
        for r in group:
            name = "Lagoa dos Patos e Faz. Kaágados" if r["name"].startswith("Fazenda Lagoa") else r["name"]
            if name == "Kalunga do Mimoso":
                name += " " + r["cd_lq"][-4:]
            left = 0
            for cls in LOW_CARBON:
                ax.barh(y, r[cls], left=left, height=.62, color=LOW_CARBON[cls][0])
                left += r[cls]
            if r["inside"]:
                ax.scatter(-.75, y, s=26, marker="D", color=LOW_CARBON[r["inside"]][0], edgecolors=INK,
                           linewidths=.5, zorder=4)
            ticks.append(y)
            labels.append(name)
            y += 1
        y += .3
    ax.set_yticks(ticks, labels=labels, fontsize=8.3)
    ax.tick_params(axis="y", pad=12, length=0)
    ax.tick_params(axis="x", length=0, labelsize=8.5)
    ax.set_ylim(y - .42, -.75)
    ax.set_xlim(-1.3, 12)
    ax.set_xticks(range(0, 13, 2))
    ax.set_xlabel("Active mining claims within 5 km", labelpad=6)
    for spine in ax.spines.values():
        spine.set_visible(False)
    ax.xaxis.grid(color="#dce6e9", lw=.7)
    ax.set_axisbelow(True)
    handles = [Patch(facecolor=LOW_CARBON[c][0], label=LABEL[c]) for c in LOW_CARBON]
    handles += [Line2D([], [], marker="D", ls="", color=LOW_CARBON[c][0], mec=INK, mew=.5,
                       label=text) for c, text in zip(LOW_CARBON, (
                           "Point inside a direct-class claim", "Point inside an indirect-class claim",
                           "Point inside a claim with no association"))]
    fig.legend(handles=handles, loc="lower center", bbox_to_anchor=(.5, .005), ncol=2, frameon=False,
               fontsize=8.2, columnspacing=1.2)
    with (output / "figure_4_localities_low_carbon.csv").open("w", encoding="utf-8", newline="") as out:
        writer = csv.DictWriter(out, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    return fig


# Figure 5 -------------------------------------------------------------------
def figure5(data):
    fig = canvas()
    tq = data["tq"]
    proc = data["proc"]
    ax = M.mapa(fig, [.02, .10, .66, .88], tq.buffer(11000).bounds, frame=True)
    selected = proc.intersection(tq).area.gt(100)
    sel = proc.loc[selected]
    assert len(sel) == 25 and Counter(sel.lc) == {"Direct": 4, "Indirect": 5, "No identified association": 16}
    M.contorno(ax, proc.loc[~selected], "#8f9b9f", .37, ls="--", zorder=2)
    draw_claims(ax, sel, .55)
    for cls in LOW_CARBON:
        part = sel.loc[sel.lc.eq(cls) & sel.FASE.str.startswith(APPLICATION)]
        M.pol(part, ax, ec=LOW_CARBON[cls][0], hatch="////", lw=.45, zorder=9)
    M.rios(ax, data["rios"], .64)
    M.contorno(ax, tq.buffer(5000), INK, .75, ls=":", zorder=10)
    M.contorno(ax, tq, INK, 1.7, zorder=11)
    M.pontos(ax, data["loc"], marker="o", facecolors="white", edgecolors=INK, s=22)
    for row in sel.loc[sel.lc.eq("Direct")].itertuples():
        point = row.geometry.intersection(tq).representative_point()
        ax.annotate(row.mineral, (point.x, point.y), fontsize=8.2, fontweight="bold", ha="center", va="center",
                    color=INK, zorder=25, path_effects=[effects.withStroke(linewidth=2.2, foreground="white")])
    M.norte(ax)
    M.escala(ax, 10, x_frac=.08)
    loc_ax = M.mapa(fig, [.70, .69, .27, .22], data["lim"].bounds, pad=8000)
    M.pol(data["lim"], loc_ax, M.OUTSIDE, M.BOUND, .55, zorder=2)
    M.pol(tq, loc_ax, "#23728b", "#124457", .55, zorder=3)
    loc_ax.text(.5, 1.03, "Location in the study area", transform=loc_ax.transAxes, fontsize=9.4,
                ha="center", va="bottom", fontweight="bold")
    def detail(cls):
        c = Counter(sel.loc[sel.lc.eq(cls)].mineral.fillna("gold"))
        return ", ".join(f"{k if k == 'REE' else k.lower()} {v}" for k, v in c.most_common())
    items = [M.preenchimento(LOW_CARBON[c][0], f"{LABEL[c]}\n({detail(c)})", .55) for c in LOW_CARBON]
    M.legenda(fig, [.695, .11, .29, .53], items + [
        Patch(facecolor="white", edgecolor=INK, hatch="////", linewidth=.55, label="Application stage"),
        M.linha("#89979e", "Other active claim", .8, "--"),
        M.simbolo_territorio("Kalunga do Mimoso"),
        M.linha(INK, "5 km buffer", .7, ":"),
        M.simbolo_localidade("Quilombola locality"),
        M.linha(M.HIDRO, "Main rivers"),
    ], "Overlapping claims (n = 25)", fontsize=8.9)
    footer(fig, ("SIRGAS 2000 / UTM 23S. Overlaps larger than 0.01 ha. Labels mark direct-class claims.", BOUNDARY_NOTE))
    return fig


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--saida", type=Path, default=ACERVO / "resultados_reproduzidos" / "en" / "exis")
    opts = parser.parse_args()
    opts.saida.mkdir(parents=True, exist_ok=True)
    data = M.dados_do_artigo()
    proc = M.leitura(M.GPKG, "ana_to_anm_processos", ["PROCESSO", "SUBS", "FASE", "ANO"])
    data["proc"] = classify(proc)
    builders = {1: figure1, 2: figure2, 3: figure3, 4: lambda d: figure4(d, opts.saida), 5: figure5}
    for n, build in builders.items():
        fig = build(data)
        if n in (1, 3, 5):
            for ax in fig.axes:
                ax.set_xlabel("")
                ax.set_ylabel("")
        target = opts.saida / f"Figure_{n}"
        fig.savefig(target.with_suffix(".png"), dpi=DPI, facecolor="white", bbox_inches="tight", pad_inches=.06)
        fig.savefig(target.with_suffix(".pdf"), dpi=DPI, facecolor="white", bbox_inches="tight", pad_inches=.06)
        fig.savefig(target.with_suffix(".tif"), dpi=DPI, facecolor="white", bbox_inches="tight", pad_inches=.06,
                    pil_kwargs={"compression": "tiff_lzw"})
        plt.close(fig)
        print(target.name, flush=True)


if __name__ == "__main__":
    main()
