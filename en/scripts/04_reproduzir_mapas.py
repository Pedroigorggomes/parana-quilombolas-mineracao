"""Rebuilds the maps of the study (municipalities, quilombola population, mining claims,
land cover trajectories and Kalunga do Mimoso) from the package data. English edition."""

import argparse
from collections import Counter
import json
from pathlib import Path

import geopandas as gpd
import matplotlib as mpl

mpl.use("Agg")

import matplotlib.patheffects as effects
import matplotlib.pyplot as plt
from matplotlib.colors import BoundaryNorm, ListedColormap, to_rgba
from matplotlib.lines import Line2D
from matplotlib.patches import Patch, Rectangle
import numpy as np
from PIL import Image
import rasterio
from rasterio.mask import mask
from rasterio.warp import Resampling, calculate_default_transform, reproject
from shapely.geometry import box

ACERVO = Path(__file__).resolve().parents[2]  # package root (scripts live in en/scripts)
GPKG = ACERVO / "dados/vetores/recorte_artigo.gpkg"
HIERARQUIA = GPKG
TRANSICAO = ACERVO / "dados/rasters/mapbiomas_transicao_simplificada_col11_2006_2025_recorte_tocantins.tif"
SIDRA = ACERVO / "dados/tabelas/sidra_9578.json"

CRS = "EPSG:31983"
DPI = 300
A5 = (210 / 25.4, 148 / 25.4)
INK = "#172a33"
MUTED = "#445661"
HIDRO = "#23669a"
OUTSIDE = "#ebeeef"
BORDA = "#5f737b"
BOUND = "#21495c"
PALETA = {
    "Construction & other": ("#939ca3", ()),
    "Agrominerals": ("#55864c", ("FOSFATO", "CALCÁRIO", "CALCÁRIO DOLOMÍTICO", "CALCÁRIO CALCÍTICO", "DOLOMITO")),
    "Ferrous & base metals": ("#b2513c", (
        "MINÉRIO DE FERRO", "FERRO", "MINÉRIO DE MANGANÊS", "MANGANÊS", "MINÉRIO DE COBRE",
        "COBRE", "MINÉRIO DE CHUMBO", "MINÉRIO DE ZINCO", "ZINCO", "MINÉRIO DE NÍQUEL", "NÍQUEL", "CÁDMIO",
    )),
    "Gold & precious metals": ("#ca911e", ("OURO", "MINÉRIO DE OURO", "PRATA", "DIAMANTE")),
    "Critical & strategic": ("#72529b", (
        "TERRAS RARAS", "MINÉRIO DE LÍTIO", "CASSITERITA", "MINÉRIO DE ESTANHO", "MINÉRIO DE TÂNTALO", "TÂNTALO",
    )),
}
CLASSE = {substancia: nome for nome, (_, valores) in PALETA.items() for substancia in valores}
QUEBRAS_MINERACAO = {}
TRANSICOES = {
    1: ("#3D7F50", "Stable natural"),
    2: ("#D1B88D", "Stable anthropic"),
    3: ("#D77B31", "Natural → farming"),
    4: ("#9B1D30", "Natural → urban,\nmining or solar"),
    5: ("#C64F43", "Other conversions"),
    6: ("#67A9CF", "Regeneration"),
    7: ("#3182BD", "Change involving\nwater"),
    8: ("#B7B7B7", "Other transitions"),
}
LOC_KALUNGA = ("1702406033321", "1716208033311")
mpl.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 10,
    "text.color": INK,
    "pdf.fonttype": 42,
    "hatch.linewidth": 0.55,
})


def leitura(path, layer, columns=None):
    dados = gpd.read_file(path, layer=layer, columns=columns)
    if dados.empty or dados.crs is None or not dados.geometry.is_valid.all():
        raise ValueError(f"Empty or invalid layer, or missing CRS: {path}:{layer}")
    return dados.to_crs(CRS)


def nome_legivel(nome):
    if "Ã" not in nome:
        return nome
    return nome.encode("latin-1").decode("utf-8")


def br(value, digits=0):
    return f"{value:,.{digits}f}"


def plano(title, subtitle=None, portrait=False):
    fig = plt.figure(figsize=A5[::-1] if portrait else A5, dpi=DPI, facecolor="white")
    fig.text(.025, .962, title, fontsize=15.2 if not portrait else 13.0, fontweight="bold", va="top")
    if subtitle:
        fig.text(.025, .909 if not portrait else .924, subtitle, fontsize=9.4, va="top", color=MUTED)
    return fig


def mapa(fig, rect, bounds, pad=0, frame=False):
    x0, y0, x1, y1 = bounds
    width, height = fig.get_size_inches()
    aspect = rect[2] * width / (rect[3] * height)
    expanded_width = max(x1 - x0 + 2 * pad, aspect * (y1 - y0 + 2 * pad))
    expanded_height = expanded_width / aspect
    xm, ym = (x0 + x1) / 2, (y0 + y1) / 2
    ax = fig.add_axes(rect, facecolor="white")
    ax.set(xlim=(xm - expanded_width / 2, xm + expanded_width / 2),
           ylim=(ym - expanded_height / 2, ym + expanded_height / 2), aspect="equal", autoscale_on=False)
    ax.set_xticks([])
    ax.set_yticks([])
    ax.set_xlabel("")
    ax.set_ylabel("")
    for spine in ax.spines.values():
        spine.set_visible(frame)
        spine.set_color("#adb8bb")
        spine.set_linewidth(.5)
    return ax


def norte(ax, tam=10):
    ax.annotate("N", (.977, .977), xytext=(.977, .875), xycoords="axes fraction",
                ha="center", va="top", fontsize=tam, fontweight="bold", color=INK,
                arrowprops={"arrowstyle": "-|>", "color": INK, "lw": .8, "mutation_scale": tam},
                path_effects=[effects.withStroke(linewidth=2, foreground="white")], zorder=60)


def escala(ax, km, nseg=2, fontsize=9.1, x_frac=.04, y_frac=.035):
    xmin, xmax = ax.get_xlim()
    ymin, ymax = ax.get_ylim()
    x0 = xmin + (xmax - xmin) * x_frac
    y0 = ymin + (ymax - ymin) * y_frac
    passo = km * 1000 / nseg
    altura = (ymax - ymin) * .013
    for i in range(nseg):
        ax.add_patch(Rectangle((x0 + i * passo, y0), passo, altura,
                               facecolor=INK if i % 2 == 0 else "white",
                               edgecolor=INK, linewidth=.6, zorder=55, clip_on=False))
    ax.text(x0 + km * 500, y0 + altura * 1.6, f"{km} km", fontsize=fontsize, color=INK,
            ha="center", va="bottom", zorder=56,
            path_effects=[effects.withStroke(linewidth=2.2, foreground="white")])
    x_px = ax.transData.transform([(x0, y0), (x0 + km * 1000, y0)])[:, 0]
    assert abs((x_px[1] - x_px[0]) / ax.bbox.width - km * 1000 / (xmax - xmin)) < 1e-10


def rodape(fig, linhas):
    fig.lines.append(Line2D([.025, .975], [.093, .093], transform=fig.transFigure, color="#a4b2b8", lw=.58))
    fig.text(.025, .080, "\n".join(linhas), fontsize=9.0, linespacing=1.18, va="top", color=MUTED)


def legenda(fig, rect, itens, title, fontsize=10, columns=1):
    ax = fig.add_axes(rect)
    ax.axis("off")
    legend = ax.legend(handles=itens, loc="upper left", borderaxespad=0, frameon=False,
                       title=title, title_fontsize=fontsize + .4, fontsize=fontsize,
                       ncols=columns, handletextpad=.55, handlelength=1.7, labelspacing=.46,
                       columnspacing=1.05)
    legend.get_title().set_fontweight("bold")
    legend.set_alignment("left")
    return legend


def pol(g, ax, fc="none", ec="none", lw=.6, **kw):
    if isinstance(g, gpd.GeoDataFrame):
        g = g.geometry
    elif not isinstance(g, gpd.GeoSeries):
        g = gpd.GeoSeries([g], crs=CRS)
    if not g.empty:
        g.plot(ax=ax, facecolor=fc, edgecolor=ec, linewidth=lw, aspect=None, **kw)


def rios(ax, dados, lw=.58):
    dados.geometry.plot(ax=ax, color=HIDRO, linewidth=lw, aspect=None, zorder=9)


def contorno(ax, geo, cor=BOUND, lw=1.18, **kw):
    pol(geo, ax, ec=cor, lw=lw, **kw)


def pontos(ax, loc, **kw):
    ax.scatter(loc.geometry.x, loc.geometry.y, zorder=20, linewidths=.65, **kw)


def preenchimento(cor, label, alpha=1.0):
    return Patch(facecolor=to_rgba(cor, alpha), edgecolor=cor, linewidth=.45, label=label)


def linha(cor, label, lw=1, style="-"):
    return Line2D([], [], color=cor, label=label, lw=lw, linestyle=style)


def simbolo_localidade(label, marker="o", mfc="white"):
    return Line2D([], [], ls="", marker=marker, mfc=mfc, mec=INK, mew=.7, markersize=5.5, label=label)


def simbolo_territorio(label="Kalunga do Mimoso Territory", hatch=None):
    return Patch(facecolor="none", edgecolor=INK, linewidth=1.3, hatch=hatch, label=label)


def localizacao(fig, rect, estado, limite):
    ax = mapa(fig, rect, estado.total_bounds, pad=12000)
    pol(estado, ax, OUTSIDE, BORDA, .55, zorder=2)
    pol(limite, ax, "#23728b", "white", .55, zorder=3)
    ax.text(.5, 1.025, "Location in Tocantins", transform=ax.transAxes,
            fontsize=9.6, va="bottom", ha="center", fontweight="bold")


def tabela_municipios(fig, municipios, *, population=None, x=.707, top=.809):
    fig.text(x, top + .034, "Municipalities", fontsize=10.7, fontweight="bold", va="center")
    if population is not None:
        fig.text(.919, top + .034, "n", fontsize=9.5, fontweight="bold", ha="right", va="center")
        fig.text(.974, top + .034, "%", fontsize=9.5, fontweight="bold", ha="right", va="center")
    for i, row in enumerate(municipios.itertuples(), start=1):
        y = top - (i - 1) * .0328
        fig.text(x, y, f"{i:02}", fontsize=9.35, fontweight="bold", va="center", color=BOUND)
        fig.text(x + .032, y, row.nome, fontsize=9.25, va="center")
        if population is not None:
            count, value = population[row.CD_MUN]
            fig.text(.919, y, br(count), fontsize=9.1, va="center", ha="right")
            fig.text(.974, y, ("<0.1" if 0 < value < .05 else br(value, 1)), fontsize=9.1, va="center", ha="right")


def numeros(ax, municipios, size=8.8):
    """Places municipality IDs on the polygons, with leader lines when labels collide."""
    fig = ax.figure
    fig.canvas.draw()
    renderer = fig.canvas.get_renderer()
    usados = []
    deslocamentos = [(0, 0)] + [(x * raio, y * raio)
        for raio in (12, 18, 26, 34, 43)
        for x, y in ((0, 1), (-1, 0), (1, 0), (0, -1), (-.7, .7), (.7, .7), (-.7, -.7), (.7, -.7))]
    for i, row in enumerate(municipios.itertuples(), start=1):
        pt = row.geometry.representative_point()
        for dx, dy in deslocamentos:
            label = ax.annotate(f"{i:02}", (pt.x, pt.y), xytext=(dx, dy), textcoords="offset points",
                                fontsize=size, fontweight="bold", ha="center", va="center",
                                zorder=30, color=INK,
                                path_effects=[effects.withStroke(linewidth=2.4, foreground="white")])
            bbox = label.get_window_extent(renderer).expanded(1.23, 1.33)
            if all(not bbox.overlaps(previous) for previous in usados) and ax.bbox.contains(*bbox.min) and ax.bbox.contains(*bbox.max):
                usados.append(bbox)
                if dx or dy:
                    ax.annotate("", (pt.x, pt.y), (dx, dy), textcoords="offset points",
                                arrowprops={"arrowstyle": "-", "color": INK, "lw": .56, "shrinkA": 4, "shrinkB": 0},
                                zorder=28)
                break
            label.remove()
        else:
            raise RuntimeError(f"No position found for label {row.nome}")


def classes_mun():
    return [(0, "#f3f4f5", "0%"), (1, "#dfdaed", "> 0 to < 1%"), (5, "#b9a3d5", "1 to < 5%"),
            (10, "#8873af", "5 to < 10%"), (100, "#513373", "≥ 10%")]


def figura1(dados):
    fig = plano("Municipalities of the Tocantins portion of the Paranã sub-basin",
                "17 municipalities • 8 fully included • 28,627.7 km²")
    ax = mapa(fig, [.024, .133, .659, .739], dados["full"].total_bounds, pad=9500)
    pol(dados["full"], ax, OUTSIDE, "#adb8bb", .43, zorder=1)
    for status, cor in (("INTEGRAL", "#8dc5ab"), ("PARCIAL", "#efc77d")):
        pol(dados["mun"].loc[dados["mun"].situacao.eq(status)], ax, cor, "#696f68", .45, zorder=3)
    contorno(ax, dados["lim"], zorder=5)
    numeros(ax, dados["mun"])
    norte(ax)
    escala(ax, 50)
    tabela_municipios(fig, dados["mun"])
    legenda(fig, [.70, .115, .276, .145], [
        preenchimento("#8dc5ab", "Fully included"),
        preenchimento("#efc77d", "Partly included"),
        preenchimento(OUTSIDE, "Area outside the study area"),
        linha(BOUND, "Study area boundary"),
    ], "Municipal coverage", fontsize=9.3)
    ax_loc = mapa(fig, [.029, .681, .112, .186], dados["state"].total_bounds, pad=14000)
    ax_loc.set_facecolor("none")
    pol(dados["state"], ax_loc, OUTSIDE, BORDA, .55, zorder=2)
    pol(dados["lim"], ax_loc, "#23728b", "white", .55, zorder=3)
    ax_loc.text(.5, -.01, "Tocantins", transform=ax_loc.transAxes, ha="center", va="top", fontsize=9.1)
    rodape(fig, ("SIRGAS 2000 / UTM 23S. ANA/DNAEE sub-basin 021 boundary intersected with Tocantins State.", "Map lines delineate study areas and do not necessarily depict accepted national boundaries.",))
    return fig


def figura3(dados):
    sidra = json.loads(SIDRA.read_text(encoding="utf-8"))
    values = {}
    for variable in sidra:
        rows = next(r["series"] for r in variable["resultados"] if
                    next(iter(r["classificacoes"][0]["categoria"].values())) == "Total")
        values[variable["variavel"]] = {s["localidade"]["id"]: int(s["serie"]["2022"])
                                        if s["serie"]["2022"].isdigit() else 0 for s in rows}
    quil = values["Pessoas quilombolas"]
    total = values["População residente"]
    assert len(quil) == len(total) == 17 and all(total[c] > 0 for c in total)
    population = {c: 100 * quil[c] / total[c] for c in total}
    fig = plano("Quilombola population and localities",
                "Quilombola people as share of municipal population • 2022 Census")
    ax = mapa(fig, [.024, .263, .593, .60], dados["lim"].bounds, pad=8500)
    mun = dados["mun"].copy()
    mun["pct"] = mun.CD_MUN.map(population)
    bins = classes_mun()
    mun["cor"] = [next(c for upper, c, _ in bins if v < upper or v == upper == 0) for v in mun.pct]
    pol(mun, ax, mun.cor.to_list(), "#707c84", .5, zorder=2)
    contorno(ax, dados["lim"], zorder=6)
    pol(dados["tq"], ax, ec=INK, lw=1.05, hatch="////", zorder=7)
    pontos(ax, dados["loc"], marker="^", facecolors="#ea8a3c", edgecolors=INK, s=22)
    numeros(ax, mun)
    norte(ax)
    escala(ax, 50, x_frac=.09)
    tabela_municipios(fig, mun, population={k: (quil[k], pct) for k, pct in population.items()}, x=.627)
    legenda(fig, [.025, .115, .276, .158], [
        preenchimento(cor, label) for _, cor, label in bins
    ], "Quilombola people (%)", fontsize=9.4, columns=2)
    legenda(fig, [.355, .115, .54, .158], [
        simbolo_territorio(hatch="////"),
        simbolo_localidade("Quilombola locality", "^", "#ea8a3c"),
        linha(BOUND, "Study area boundary"),
    ], "Legend", fontsize=9.4)
    rodape(fig, ("SIRGAS 2000 / UTM 23S. Municipal shapes clipped by the sub-basin.",
                 "Counts and percentages refer to whole municipalities."))
    return fig


def mineracao(ax, dados, alpha, zorder=5):
    for classe, (cor, _) in PALETA.items():
        grupo = dados.loc[dados.classe.eq(classe)]
        if grupo.empty:
            continue
        pol(grupo, ax, to_rgba(cor, alpha), to_rgba(cor, .7), .33, zorder=zorder)


def figura4(dados):
    fig = plano("Active mining claims and quilombola presence",
                "Tocantins portion of the Paranã River sub-basin • August 2026")
    ax = mapa(fig, [.024, .145, .665, .725], dados["lim"].bounds, pad=9000)
    contorno(ax, dados["mun"], "#aab4b8", .47, zorder=2)
    processos = dados["proc"]
    counts = Counter(processos.classe)
    assert sorted(counts.values()) == [63, 155, 253, 258, 263]
    mineracao(ax, processos, .54)
    rios(ax, dados["rios"])
    contorno(ax, dados["tq"], INK, 1.6, zorder=11)
    pontos(ax, dados["loc"], marker="o", facecolors="white", edgecolors=INK, s=22)
    contorno(ax, dados["lim"], zorder=10)
    norte(ax)
    escala(ax, 50)
    localizacao(fig, [.706, .572, .266, .249], dados["state"], dados["lim"])
    itens = [preenchimento(PALETA[nome][0], f"{QUEBRAS_MINERACAO.get(nome, nome)} ({counts[nome]})", .54)
             for nome in reversed(PALETA)]
    legenda(fig, [.704, .124, .276, .414], itens + [
        simbolo_territorio("Kalunga do Mimoso"),
        simbolo_localidade("Quilombola locality (18)"),
        linha(HIDRO, "Main rivers"),
        linha(BOUND, "Study area boundary"),
    ], "Active claims (n = 992)", fontsize=9.65)
    rodape(fig, ("SIRGAS 2000 / UTM 23S. Counts refer to claims; polygons may overlap.", "Map lines delineate study areas and do not necessarily depict accepted national boundaries.",))
    return fig


def raster_transicao(limite):
    with rasterio.open(TRANSICAO) as src:
        shape = gpd.GeoSeries([limite], crs=CRS).to_crs(src.crs).iloc[0]
        recorte, tr = mask(src, [shape], crop=True, indexes=1)
        freq = np.bincount(recorte.ravel(), minlength=9)[1:]
        assert len(freq) == 8 and (freq > 0).all()
        bounds = rasterio.transform.array_bounds(*recorte.shape, tr)
        proj, width, height = calculate_default_transform(
            src.crs, CRS, recorte.shape[1], recorte.shape[0], *bounds, resolution=105)
        result = np.zeros((height, width), dtype=np.uint8)
        reproject(recorte, result, src_transform=tr, src_crs=src.crs, src_nodata=0,
                  dst_transform=proj, dst_crs=CRS, dst_nodata=0, resampling=Resampling.nearest)
    left, bottom, right, top = rasterio.transform.array_bounds(height, width, proj)
    return np.ma.masked_equal(result, 0), (left, right, bottom, top), 100 * freq / freq.sum()


def figura7(dados):
    fig = plano("Land cover and land use change trajectories",
                "Tocantins portion of the Paranã River sub-basin • 2006–2025")
    ax = mapa(fig, [.024, .133, .665, .739], dados["full"].total_bounds, pad=9000)
    pol(dados["full"], ax, OUTSIDE, "#adb8bb", .43, zorder=1)
    raster, extent, pct = raster_transicao(dados["lim"])
    esperado = [64.16, 12.58, 15.49, .01, .05, 1.28, .51, 5.91]
    if not np.allclose(pct, esperado, atol=.011):
        raise ValueError(f"Transition shares differ from the published figure: {pct}")
    cmap = ListedColormap([v[0] for v in TRANSICOES.values()])
    ax.imshow(raster, extent=extent, interpolation="none", cmap=cmap,
              norm=BoundaryNorm(np.arange(.5, 9.5), cmap.N), zorder=3)
    contorno(ax, dados["lim"], zorder=5)
    norte(ax)
    escala(ax, 50)
    localizacao(fig, [.704, .584, .272, .237], dados["state"], dados["lim"])
    fig.text(.697, .577, "Change trajectories", fontsize=10.2, fontweight="bold", va="top")
    y = .528
    for i, (cor, nome) in TRANSICOES.items():
        fig.patches.append(Rectangle((.698, y - .011), .018, .022, facecolor=cor, edgecolor=cor,
                                     transform=fig.transFigure))
        fig.text(.724, y, nome, fontsize=9.2, va="center")
        fig.text(.974, y, f"{br(pct[i - 1], 2)}%", fontsize=9.2, ha="right", va="center")
        y -= .053 if "\n" in nome else .041
    rodape(fig, ("SIRGAS 2000 / UTM 23S. Original product resolution 30 m.", "Map lines delineate study areas and do not necessarily depict accepted national boundaries.",
                 "Percentages of the mapped area within the study area."))
    return fig






def figura9(dados):
    fig = plano("Mining claims overlapping Kalunga do Mimoso",
                "Active mining claims by substance class and phase • August 2026")
    tq = dados["tq"]
    view = tq.buffer(11000)
    ax = mapa(fig, [.024, .147, .657, .717], view.bounds, frame=True)
    proc = dados["proc"]
    selected = proc.intersection(tq).area.gt(100)
    counts = Counter(proc.loc[selected].classe)
    assert sorted(counts.values()) == [3, 6, 16]
    other = proc.loc[~selected]
    contorno(ax, other, "#8f9b9f", .37, ls="--", zorder=2)
    mineracao(ax, proc.loc[selected], .52)
    for classe, (cor, _) in PALETA.items():
        sel = selected & proc.classe.eq(classe) & proc.FASE.str.startswith("REQUERIMENTO")
        pol(proc.loc[sel], ax, ec=cor, hatch="////", lw=.45, zorder=7)
    rios(ax, dados["rios"], .64)
    contorno(ax, tq.buffer(5000), INK, .75, ls=":", zorder=10)
    contorno(ax, tq, INK, 1.7, zorder=11)
    loc = dados["loc"]
    focus = loc.loc[loc.CD_LQ.isin(LOC_KALUNGA)]
    pontos(ax, loc, marker="o", facecolors="white", edgecolors=INK, s=22)
    for row in focus.itertuples():
        point = row.geometry
        ax.annotate("Kalunga do Mimoso", (point.x, point.y), xytext=(5, 4), textcoords="offset points",
                    fontsize=9.2, fontweight="bold", path_effects=[effects.withStroke(linewidth=2.4, foreground="white")],
                    zorder=22)
    norte(ax)
    escala(ax, 10, x_frac=.10)
    loc_ax = mapa(fig, [.704, .570, .272, .235], dados["lim"].bounds, pad=8000)
    pol(dados["lim"], loc_ax, OUTSIDE, BOUND, .55, zorder=2)
    pol(tq, loc_ax, "#23728b", "#124457", .55, zorder=3)
    loc_ax.text(.5, 1.03, "Location in the study area", transform=loc_ax.transAxes,
                fontsize=9.6, ha="center", va="bottom", fontweight="bold")
    legenda(fig, [.697, .125, .278, .414], [
        *[preenchimento(PALETA[nome][0], f"{QUEBRAS_MINERACAO.get(nome, nome)} ({counts[nome]})", .52)
          for nome in reversed(PALETA) if nome in counts],
        Patch(facecolor="white", edgecolor=INK, hatch="////", linewidth=.55, label="Application phase"),
        linha("#89979e", "Other active claim", .8, "--"),
        simbolo_territorio("Kalunga do Mimoso"),
        linha(INK, "5 km buffer", .7, ":"),
        simbolo_localidade("Quilombola locality"),
        linha(HIDRO, "Main rivers"),
    ], "Overlapping claims\n(n = 25)", fontsize=9.45)
    rodape(fig, ("SIRGAS 2000 / UTM 23S. Mapped intersections exceed 0.01 ha.", "Map lines delineate study areas and do not necessarily depict accepted national boundaries.",))
    return fig


def dados_do_artigo():
    limites = leitura(GPKG, "ana_to_limite", ["area_km2"])
    limite = limites.geometry.iloc[0]
    full = leitura(HIERARQUIA, "municipios_to_completos", ["CD_MUN", "NM_MUN", "situacao"])
    mun = leitura(GPKG, "ana_to_saude_municipios", ["CD_MUN", "NM_MUN", "situacao"])
    mun["nome"] = mun.NM_MUN.map(nome_legivel)
    mun.sort_values("nome", inplace=True)
    proc = leitura(GPKG, "ana_to_anm_processos", ["PROCESSO", "SUBS", "FASE"])
    proc["classe"] = proc.SUBS.map(CLASSE).fillna("Construction & other")
    assert proc.PROCESSO.nunique() == len(proc) == 992
    assert mun.CD_MUN.nunique() == len(mun) == 17 and mun.situacao.eq("INTEGRAL").sum() == 8
    assert abs(limites.area_km2.iloc[0] - 28627.7) < .05
    assert mun.geometry.union_all().symmetric_difference(limite).area / limite.area < .0001
    loc = leitura(GPKG, "ana_to_local_quilomb", ["CD_LQ"])
    assert loc.CD_LQ.nunique() == len(loc) == 18
    territorios = leitura(GPKG, "ana_to_territ_quilomb", ["fonte_territorio"])
    return {
        "lim": limite, "mun": mun, "full": full, "proc": proc, "loc": loc,
        "tq": territorios.loc[territorios.fonte_territorio.eq("INCRA")].geometry.item(),
        "rios": leitura(GPKG, "ana_to_hidro_principal", ["nome"]),
        "state": leitura(HIERARQUIA, "limite_tocantins", ["CD_UF"]),
    }


# Numbering follows the final version of the Portuguese article.
FIGURAS = {
    1: (figura1, "municipios"),
    3: (figura3, "populacao_quilombola"),
    4: (figura4, "processos_minerarios"),
    6: (figura7, "transicoes_cobertura"),
    8: (figura9, "kalunga_mimoso"),
}


def main():
    global GPKG, HIERARQUIA, TRANSICAO, SIDRA
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--saida", type=Path, default=ACERVO / "resultados_reproduzidos" / "en")
    parser.add_argument("--gpkg", type=Path, default=GPKG)
    parser.add_argument("--hierarquia", type=Path, help="Complementary GeoPackage, if the layers are stored separately.")
    parser.add_argument("--transicao", type=Path, default=TRANSICAO)
    parser.add_argument("--sidra", type=Path, default=SIDRA)
    parser.add_argument("--figuras", nargs="+", type=int, choices=FIGURAS, default=tuple(FIGURAS))
    opts = parser.parse_args()
    GPKG = opts.gpkg
    HIERARQUIA = opts.hierarquia or opts.gpkg
    TRANSICAO = opts.transicao
    SIDRA = opts.sidra
    opts.saida.mkdir(parents=True, exist_ok=True)
    dados = dados_do_artigo()
    for n in opts.figuras:
        gerar, nome = FIGURAS[n]
        fig = gerar(dados)
        fig.canvas.draw()
        dpi_tolerance = 1
        renderer = fig.canvas.get_renderer()
        for obj in fig.findobj(mpl.text.Text):
            if not obj.get_visible() or not obj.get_text():
                continue
            bounds = obj.get_window_extent(renderer)
            if bounds.xmin < -dpi_tolerance or bounds.xmax > fig.bbox.xmax + dpi_tolerance:
                raise ValueError(f"Figure {n}: label outside the canvas: {obj.get_text()}")
            if bounds.ymin < -dpi_tolerance or bounds.ymax > fig.bbox.ymax + dpi_tolerance:
                raise ValueError(f"Figure {n}: label outside the canvas: {obj.get_text()}")
        destino = opts.saida / f"figura_{n:02d}_{nome}"
        for _ax in fig.axes:
            _ax.set_xlabel(""); _ax.set_ylabel("")
        fig.savefig(destino.with_suffix(".png"), dpi=DPI, facecolor="white")
        fig.savefig(destino.with_suffix(".pdf"), dpi=DPI, facecolor="white")
        with Image.open(destino.with_suffix(".png")) as image:
            assert all(abs(px - inch * DPI) <= 1 for px, inch in zip(image.size, fig.get_size_inches()))
            assert image.convert("RGB").getpixel((0, 0)) == (255, 255, 255)
        print(destino.name, flush=True)
        plt.close(fig)


if __name__ == "__main__":
    main()
