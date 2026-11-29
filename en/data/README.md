# Study data

The main study area is the part of ANA/DNAEE sub-basin 021 located in Tocantins. The SEPLAN-TO state basin T3 is used for land cover comparison. The catalogue identifies the edition of each source, the official addresses and the files used. SIGMINE stock data correspond to the collection of 21 August 2026.

| Folder | Content |
|---|---|
| `limites/` | Sub-basin 021 and the Tocantins state boundary, edition as in the catalogue |
| `vetores/` | GeoPackage with the article layers and the 18 census localities used for buffers |
| `rasters/` | MapBiomas Collection 11 clips: 2025 cover and 2006–2025 transitions, 30 m |
| `tabelas/` | Census aggregates, MapBiomas comparisons, low-carbon classification of claims, ANM phases, incidence and proximity, CFEM by substance and historical periodisation |

## Units and interpretation

- `recorte_artigo.gpkg` layers are in SIRGAS 2000 / UTM zone 23S (EPSG:31983); municipal and state vectors are in SIRGAS 2000 (EPSG:4674).
- In `ana_to_anm_processos`, `PROCESSO` is the public claim number, `ANO` the year of filing, `SUBS` and `FASE` the declared substance and phase, `USO` the declared use, `AREA_HA` the cadastral area in hectares, `area_recorte_to_km2` and `area_rec_km2` intersection areas in km², and `evid_guia_utilizacao` flags a trial mining permit.
- Union area is calculated after dissolving overlaps; gross areas in Table 1 are sums by phase.
- Locality tables use census units identified by `cd_lq`. Distances are in kilometres. Counts within 5 and 10 km include claims that contain the point.
- MapBiomas areas are in hectares; percentages use the mapped area of each profile or buffer. Detailed raster codes are initial class × 100 + final class; the simplified raster groups transitions by land use group.
- `saneamento_censo_2022.csv` and `saneamento_territorios_censo_2022.csv` use permanent private occupied households (DPPO). Prefixes `pct_` and `dif_pp_` indicate percentages and percentage-point differences.
- CFEM totals are in nominal Brazilian reais and aggregate the 37 claims with positive payments.
- `classificacao_transicao_energetica.csv` gives the direct, indirect and unassociated classes used in Table 2 of the article.
- National SIGMINE files and MapBiomas mosaics can be obtained from the official addresses. SIGMINE is dynamic; record the access date of new copies.

See the [source catalogue](../../fontes/catalogo_bases.csv) and the [MapBiomas mosaic metadata](../../fontes/mapbiomas_origem_anuais.csv).
