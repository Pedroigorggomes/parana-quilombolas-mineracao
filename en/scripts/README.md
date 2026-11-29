# Reproducing the article outputs

The analytical routines were adapted from the authors' scripts to run with relative paths and the data subset used in the article. They were checked with Python 3.14 and the versions in `requirements.txt`.

From the package root (the folder that contains `dados/`). This folder holds the English editions of scripts 03 and 04 and the new script 06; scripts 01, 02 and 05 have no visible labels and are shared with the Portuguese edition in `../../scripts/`.

```sh
python -m pip install -r requirements.txt
python -B en/scripts/03_reproduzir_graficos_e_tabela.py
python -B en/scripts/04_reproduzir_mapas.py
python -B en/scripts/06_figures_exis.py
python -B scripts/02_reproduzir_indicadores_espaciais.py
```

The commands run offline. Data are read from `dados/` and the English results are written to `resultados_reproduzidos/en/`. Use `--saida PATH` to write elsewhere.

| Script | Inputs | Outputs |
| --- | --- | --- |
| `03_reproduzir_graficos_e_tabela.py` | `dados/vetores/recorte_artigo.gpkg` and the locality distance and count tables | Cycles chart, claims by year of filing, pressure on localities (PNG/PDF), their CSVs and the Table 1 CSV |
| `04_reproduzir_mapas.py` | Study area GeoPackage, SIDRA table 9578 and the simplified MapBiomas transition raster | Maps of municipalities, quilombola population, claims, land cover trajectories and Kalunga do Mimoso (PNG/PDF) |
| `02_reproduzir_indicadores_espaciais.py` | Study area GeoPackage and land cover areas by profile and year | `indicadores_espaciais.json`, `proximidade_localidades.csv`, `cobertura_terra_percentuais.csv` |
| `06_figures_exis.py` | Study area GeoPackage, locality distance table and the simplified MapBiomas transition raster | Figures 1–5 of the English article (PNG, PDF, TIFF) and `figure_4_localities_low_carbon.csv` |
| `01_coletar_ou_verificar_anm.py` | Official addresses and hashes of the 21/08/2026 versions | Verification of historical files, or download to a separate folder with a collection log |

Alternative inputs: `03_reproduzir_graficos_e_tabela.py --gpkg FILE --tabelas FOLDER`; `04_reproduzir_mapas.py --gpkg FILE --hierarquia FILE --transicao FILE --sidra FILE`; a subset of maps with `--figuras 1 4 8`; `02_reproduzir_indicadores_espaciais.py --gpkg FILE --mapbiomas FILE`.

Output files keep descriptive Portuguese names (for example `figura_04_processos_minerarios.png`). The `en/figures/` folder holds the English figures as `figure_01.png` to `figure_08.png`; `en/figures/index.csv` maps them to the figures of the article. `en/figures/exis/` holds the five figures of the English article. Every map carries the note "Map lines delineate study areas and do not necessarily depict accepted national boundaries."

## Checks built into the scripts

- Claims by year: 992 claims, of which 967 were filed from 2003 to 2026; the series is the year of filing of claims active on 21/08/2026.
- Locality pressure: cumulative counts for the 18 localities; points inside polygons are included in distance counts.
- Table 1: six legal statuses; gross area sums cadastral areas by group, including overlaps. The total of 2,158,088 ha sums the rounded rows (2,158,086.88 ha before rounding).
- Spatial indicators: regional union covers 63.8% of the study area in UTM 23S; 14 localities inside claims and 18 within 5 km; 25 intersections over 0.01 ha with Kalunga do Mimoso, union 44,167.62 ha, 76.9% of the perimeter.
- MapBiomas: in the ANA 021 × Tocantins profile, natural vegetation falls from 84.6% to 70.0% and pasture rises from 13.4% to 24.7% between 2006 and 2025.
- Low-carbon figures (`06_figures_exis.py`): 237 direct, 84 indirect and 671 other claims; 25 claims over Kalunga do Mimoso (4 direct, 5 indirect, 16 other); 5 km counts per locality equal to those in `dados/tabelas/localidades_distancias.csv`; median of 6 claims within 5 km.

## Dynamic ANM files

To compare a historical copy with the collection manifest:

```sh
python -B scripts/01_coletar_ou_verificar_anm.py sigmine --verificar PATH_TO_ZIP
python -B scripts/01_coletar_ou_verificar_anm.py cfem --verificar PATH_TO_CSV
```

`--saida PATH` downloads from the ANM, which may serve updated data. Use `--aceitar-atualizacao` only for a new collection and keep its results in a separate folder.
