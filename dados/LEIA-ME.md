# Dados do estudo

O recorte principal corresponde à parte da sub-bacia ANA/DNAEE 021 situada no Tocantins. O recorte estadual T3 da SEPLAN-TO aparece na comparação de cobertura e uso da terra. O catálogo identifica a edição de cada fonte, os endereços oficiais e os arquivos deste acervo utilizados nas análises. Os dados de estoque do SIGMINE correspondem à coleta de 21 de agosto de 2026.

| Pasta | Conteúdo |
|---|---|
| `limites/` | Sub-bacia ANA/DNAEE 021 e limite estadual de Tocantins, com a edição indicada no catálogo. |
| `vetores/` | GeoPackage com camadas do artigo e arquivo de 18 localidades do Censo 2022 para cálculo dos entornos. |
| `rasters/` | Recortes de cobertura 2025 e transições 2006–2025 da Coleção 11 do MapBiomas, na grade de origem de 30 m. |
| `tabelas/` | Valores censitários agregados, comparações do MapBiomas, classificação de processos, fases minerárias, incidência e proximidade, CFEM por substância e periodização histórica. |

## Unidades e interpretação

- O arquivo `recorte_artigo.gpkg` tem as camadas temáticas em SIRGAS 2000 / UTM zona 23S (EPSG:31983). Os vetores de municípios completos e do estado estão em SIRGAS 2000 (EPSG:4674).
- Em `ana_to_anm_processos`, `PROCESSO` identifica o cadastro público, `ANO` indica o ano de protocolo, `SUBS` e `FASE` registram substância declarada e fase minerária, `USO` registra o uso declarado, `AREA_HA` é a área cadastrada em hectare, `area_recorte_to_km2` e `area_rec_km2` são áreas de interseção em quilômetro quadrado e `evid_guia_utilizacao` sinaliza registro de guia de utilização. A geometria é a feição usada no cruzamento.
- A área de união é calculada após dissolução de sobreposições. As áreas brutas da Tabela 1 são somas por fase. O arredondamento cumulativo das classes pode diferir do arredondamento da soma original.
- As tabelas de localidades usam unidades censitárias identificadas por `cd_lq`. As distâncias são em quilômetros. As quantidades a até 5 e 10 km incluem os processos incidentes. A geometria pública representa localidades do Censo 2022.
- Para MapBiomas, as áreas tabulares estão em hectares e os percentuais usam a área mapeada do respectivo perfil ou entorno. O código do raster detalhado é a classe inicial multiplicada por 100, somada à classe final. A versão simplificada reúne transições por grupos de uso da terra.
- `saneamento_censo_2022.csv` e `saneamento_territorios_censo_2022.csv` usam domicílios particulares permanentes ocupados (DPPO), com universos detalhados nas linhas. Os prefixos `pct_` e `dif_pp_` indicam valores em porcentagem e em pontos percentuais, respectivamente.
- O total de CFEM por substância é expresso em reais nominais. O CSV preserva agregações dos 37 processos com registro positivo. O endereço da base nacional e o SHA-256 do instantâneo consultado estão no catálogo.
- Os arquivos vetoriais nacionais do SIGMINE e os mosaicos do MapBiomas podem ser obtidos pelos endereços oficiais. A base nacional SIGMINE é dinâmica. A data de consulta de novas cópias deve ser registrada nas comparações.

Veja [catálogo de fontes](../fontes/catalogo_bases.csv) e [metadados dos mosaicos nacionais](../fontes/mapbiomas_origem_anuais.csv).
