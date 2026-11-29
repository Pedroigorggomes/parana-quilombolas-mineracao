# Data and code: critical minerals, mining claims and quilombola territories in the Paranã River sub-basin (Tocantins, Brazil)

Replication package for the study of the Tocantins portion of the ANA/DNAEE hydrographic sub-basin 021 (Paranã River). Version 1.1.0, 2026. **English edition.** [Versão em português](../README.md).

**Authors:** Kellen Lagares Ferreira Silva, Claudete Manoel, Douglas Rangel Batista Monteiro, Milena Cristina Azevedo Gloria and Pedro Igor Galvão Gomes.

**How to cite:** Lagares Ferreira Silva, K., Manoel, C., Batista Monteiro, D.R., Azevedo Gloria, M.C., Galvão Gomes, P.I., 2026. Data and code: critical minerals, mining claims and quilombola territories in the Paranã River sub-basin (Tocantins, Brazil), version 1.1.0. Zenodo. https://doi.org/10.5281/zenodo.24576684 (all versions are listed on the record page).

Version 1.1.0 makes the package bilingual. The Portuguese edition (version 1.0.0) stays at the package root. This `en/` folder holds the English documentation, the scripts with English labels, comments and messages, the figures in English and the figures prepared for the English article on critical minerals (`figures/exis/`). Data are shared by both editions and live once in `../dados/` and `../fontes/`; data, methods and results of version 1.0.0 are unchanged. File, layer and column names are kept in Portuguese so that scripts and earlier citations remain valid; a glossary is given below.

## Contents

| Folder | Content |
|---|---|
| [../dados/](../dados/) (data, shared) | Vector clips in GeoPackage and GeoJSON, 30 m MapBiomas raster clips and analysis tables in CSV or JSON. English guide: [data/README.md](data/README.md) |
| [../fontes/](../fontes/) (sources, shared) | Catalogue of official sources with download links, editions, dates, derived files and hashes; reference matrix. English guide: [sources/README.md](sources/README.md) |
| [scripts/](scripts/) | Scripts 03, 04 and 06 with English labels; scripts 01, 02 and 05 are language-neutral and stay in [../scripts/](../scripts/) |
| [figures/](figures/) | The eight figures of the study in English (`figure_01.png` to `figure_08.png`, see `index.csv`) |
| [figures/exis/](figures/exis/) | Five new figures that classify claims by their association with low-carbon technologies (direct, indirect, none) |
| [../SHA256SUMS.txt](../SHA256SUMS.txt) | SHA-256 of every file in the package |

## Data processing

1. **Study area.** The boundary of ANA/DNAEE sub-basin 021 was intersected with the state boundary of Tocantins. The IBGE municipal grid identifies the 17 municipalities and their clipped parts. The SEPLAN-TO basin T3 is a complementary unit for land cover comparison.
2. **Mining.** Active claims were downloaded from the ANM SIGMINE cadastre on 21 August 2026, validated and clipped in SIRGAS 2000 / UTM 23S. Covered area uses the union of polygons; gross area in Table 1 uses cadastral areas, which may overlap. CFEM royalties from January 2022 to August 2026 are aggregated by substance.
3. **Territories and sanitation.** Claims were crossed with the 18 quilombola census localities and the only official perimeter in the area (Kalunga do Mimoso), using incidence and 5 km and 10 km distances. 2022 census tabulations distinguish whole municipalities from officially delimited territories.
4. **Land cover.** MapBiomas Collection 11 tabulations compare 2006, 2016 and 2025. Raster clips keep the 2006–2025 transitions. Buffer statistics refer to the union of 1 km and 2 km circles around the localities, with geodesic cell areas.
5. **Literature.** The reference matrix links cited sources to available metadata and verification records. Generative AI supported literature search, Python programming and translation; all outputs were checked by the authors.

[../fontes/catalogo_bases.csv](../fontes/catalogo_bases.csv) identifies the original of each dataset and the layer or table that represents it. Large national originals are referenced by official links. Dynamic databases may serve versions later than the collection date; use the versioned clips in this package to reproduce the published numbers.

## Reproduction

From the package root (not from `en/`), with Python 3.14:

```sh
python -m pip install -r requirements.txt
python -B scripts/02_reproduzir_indicadores_espaciais.py
python -B en/scripts/03_reproduzir_graficos_e_tabela.py
python -B en/scripts/04_reproduzir_mapas.py
python -B en/scripts/06_figures_exis.py
python -B scripts/05_verificar_integridade.py
```

The analytical scripts run offline with the files provided. The English scripts write to `resultados_reproduzidos/en/` (reproduced results) and `resultados_reproduzidos/en/exis/`. Use `--saida PATH` (output) to choose another folder. The scripts check the published values with assertions: 992 active claims, 63.84% coverage, 14 localities inside claims, 25 intersections over Kalunga do Mimoso covering 76.9% of the perimeter. See [scripts/README.md](scripts/README.md).

| Script | Produces |
|---|---|
| `../scripts/01_coletar_ou_verificar_anm.py` (collect or verify ANM data) | Verifies the historical ANM files against stored hashes, or downloads a new snapshot to a separate folder |
| `../scripts/02_reproduzir_indicadores_espaciais.py` (spatial indicators) | `indicadores_espaciais.json`, `proximidade_localidades.csv`, `cobertura_terra_percentuais.csv` |
| `scripts/03_reproduzir_graficos_e_tabela.py` (charts and table) | Charts of cycles, filings by year and pressure on localities; Table 1 (legal status) |
| `scripts/04_reproduzir_mapas.py` (maps) | Maps of municipalities, quilombola population, claims, land cover trajectories and Kalunga do Mimoso |
| `scripts/06_figures_exis.py` (low-carbon figures) | Figures 1–5 of the English article: claims by low-carbon class, filings by year and substance, land cover trajectories with localities, claims within 5 km of each locality, and claims over Kalunga do Mimoso |
| `../scripts/05_verificar_integridade.py` (integrity check) | Checks every file against `SHA256SUMS.txt` |

### Low-carbon classification

`06_figures_exis.py` groups declared substances as in Table 2 of the English article. Direct association (IEA, 2021): manganese, copper, rare earth elements, lithium, nickel and zinc (237 claims). Indirect association (secondary role in steel, alloys and electronics; Brazilian strategic minerals list): iron, tin, titanium, tantalum, zirconium and beryl (84 claims). No identified association: gold, agrominerals, construction materials and others (671 claims). The script stops if these counts change.

## Glossary of Portuguese names

| Term | Meaning |
|---|---|
| processo / processos minerários | mining claim(s) in the ANM cadastre |
| fase | ANM phase (legal status) of a claim |
| SUBS / substância | declared substance |
| USO | declared use |
| ANO | year of filing |
| AREA_HA | cadastral area (ha) |
| localidade quilombola (`cd_lq`) | quilombola census locality (IBGE code) |
| território / perímetro | officially delimited territory (INCRA) |
| recorte | study area clip |
| entorno | buffer around localities |
| cobertura / uso da terra | land cover / land use |
| saneamento | sanitation; DPPO = permanent private occupied households |
| CFEM | Financial Compensation for the Exploitation of Mineral Resources (mining royalty) |
| associação direta / indireta | direct / indirect association with low-carbon technologies |
| pct_ / dif_pp_ | percentage / difference in percentage points |

## Licences

See [LICENSE.md](LICENSE.md) (English) or [../LICENSE.md](../LICENSE.md) (Portuguese) and the [source catalogue](../fontes/catalogo_bases.csv). Code by the authors: MIT. Documentation, figures and tabulations by the authors: CC BY 4.0. Third-party sources keep their original credits and conditions.
