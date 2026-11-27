"""Recalcula indicadores espaciais do artigo a partir dos vetores recortados."""

from argparse import ArgumentParser
from collections import defaultdict
import csv
import json
from pathlib import Path

import geopandas as gpd

ACERVO = Path(__file__).resolve().parents[1]
CRS = "EPSG:31983"


def ler(arquivo, camada, colunas):
    quadro = gpd.read_file(arquivo, layer=camada, columns=colunas).to_crs(CRS)
    if quadro.empty or not quadro.geometry.is_valid.all():
        raise ValueError(f"Camada vazia ou com geometrias inválidas: {camada}")
    return quadro


def indicadores(gpkg, saida):
    area_base = ler(gpkg, "ana_to_limite", ["area_km2"])
    limite = area_base.geometry.item()
    processos = ler(gpkg, "ana_to_anm_processos", ["PROCESSO"])
    geometrias = processos.geometry
    localidades = ler(gpkg, "ana_to_local_quilomb", ["CD_LQ"])
    territorio = ler(gpkg, "ana_to_territ_quilomb", ["fonte_territorio"])
    territorio = territorio.loc[territorio.fonte_territorio.eq("INCRA")].geometry.item()
    assert len(processos) == processos.PROCESSO.nunique() == 992
    assert len(localidades) == localidades.CD_LQ.nunique() == 18

    sobreposicoes = geometrias.intersection(territorio)
    sobreposicoes = sobreposicoes.loc[sobreposicoes.area.gt(100)]
    cobertura = geometrias.intersection(limite).union_all().area / limite.area
    cobertura_territorio = sobreposicoes.union_all().area / territorio.area

    proximidade = []
    for linha in localidades.sort_values("CD_LQ").itertuples(index=False):
        distancias = geometrias.distance(linha.geometry)
        proximidade.append({
            "cd_lq": linha.CD_LQ,
            "dentro_n": int(geometrias.contains(linha.geometry).sum()),
            "ate5km_n": int(distancias.le(5000).sum()),
            "ate10km_n": int(distancias.le(10000).sum()),
            "dist_min_km": round(float(distancias.min()) / 1000, 6),
        })

    resumo = {
        "n_processos_ativos": len(processos),
        "area_recorte_km2_projecao_equivalente": float(area_base.area_km2.item()),
        "area_recorte_km2_utm_23s": limite.area / 1e6,
        "pct_recorte_coberto_uniao": 100 * cobertura,
        "n_localidades": len(proximidade),
        "localidades_em_processo": sum(p["dentro_n"] > 0 for p in proximidade),
        "localidades_ate_5km": sum(p["ate5km_n"] > 0 for p in proximidade),
        "kalunga_area_ha": territorio.area / 1e4,
        "kalunga_processos_intersecao_maior_0_01_ha": len(sobreposicoes),
        "kalunga_area_uniao_processos_ha": sobreposicoes.union_all().area / 1e4,
        "kalunga_pct_coberto_uniao": 100 * cobertura_territorio,
    }
    assert round(resumo["area_recorte_km2_utm_23s"], 1) == 28651.0
    assert round(resumo["pct_recorte_coberto_uniao"], 1) == 63.8
    assert resumo["localidades_em_processo"] == 14
    assert resumo["localidades_ate_5km"] == 18
    assert len(sobreposicoes) == 25
    assert round(resumo["kalunga_pct_coberto_uniao"], 1) == 76.9

    saida.mkdir(parents=True, exist_ok=True)
    (saida / "indicadores_espaciais.json").write_text(
        json.dumps(resumo, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    with (saida / "proximidade_localidades.csv").open("w", encoding="utf-8", newline="") as out:
        writer = csv.DictWriter(out, fieldnames=list(proximidade[0]))
        writer.writeheader()
        writer.writerows(proximidade)
    print("Indicadores espaciais conferidos com os valores do artigo.")


def cobertura_terra(tabela, saida):
    with tabela.open(encoding="utf-8-sig", newline="") as source:
        rows = list(csv.DictReader(source))
    totais = defaultdict(float)
    for row in rows:
        totais[row["perfil"], int(row["ano"])] += float(row["area_ha"])
    assert set(totais) == {
        (perfil, ano)
        for perfil in ("ANA_021_TO", "SEPLAN_T3")
        for ano in (2006, 2016, 2025)
    }
    percentuais = {}
    for row in rows:
        chave = row["perfil"], int(row["ano"])
        denominador = totais[chave]
        assert abs(denominador - float(row["area_mapeada_ha"])) < 0.01
        percentual = 100 * float(row["area_ha"]) / denominador
        assert abs(percentual - float(row["percentual_area_mapeada"])) < 1e-5
        row["percentual_area_mapeada"] = f"{percentual:.8f}"
        percentuais[chave + (row["grupo_analitico"],)] = round(percentual, 1)
    assert [percentuais["ANA_021_TO", ano, "Vegetação natural"] for ano in (2006, 2025)] == [84.6, 70.0]
    assert [percentuais["ANA_021_TO", ano, "Pastagem"] for ano in (2006, 2025)] == [13.4, 24.7]

    saida.mkdir(parents=True, exist_ok=True)
    with (saida / "cobertura_terra_percentuais.csv").open("w", encoding="utf-8", newline="") as out:
        writer = csv.DictWriter(out, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def main():
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("--gpkg", type=Path, default=ACERVO / "dados/vetores/recorte_artigo.gpkg")
    cli.add_argument("--mapbiomas", type=Path, default=ACERVO / "dados/tabelas/mapbiomas_perfis_grupos.csv")
    cli.add_argument("--saida", type=Path, default=ACERVO / "resultados_reproduzidos")
    args = cli.parse_args()
    indicadores(args.gpkg, args.saida)
    cobertura_terra(args.mapbiomas, args.saida)


if __name__ == "__main__":
    main()
