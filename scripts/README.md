# Reprodução dos produtos do artigo

As rotinas analíticas foram adaptadas dos scripts dos autores para executar com caminhos relativos e com o subconjunto de dados empregado no artigo. A conferência foi feita em Windows com Python 3.14.2 e as versões do arquivo `requirements.txt`.

Na raiz do acervo:

```sh
python -m pip install -r requirements.txt
python -B scripts/03_reproduzir_graficos_e_tabela.py
python -B scripts/04_reproduzir_mapas.py
python -B scripts/02_reproduzir_indicadores_espaciais.py
```

Os três comandos executam sem acesso à internet. Os dados fornecidos são lidos em `dados/` e os resultados são gravados em `resultados_reproduzidos/`. Use `--saida CAMINHO` para trabalhar em diretório próprio.

| Script | Insumos | Produtos |
| --- | --- | --- |
| `03_reproduzir_graficos_e_tabela.py` | `dados/vetores/recorte_artigo.gpkg` e as tabelas de distâncias e contagens de localidades | Figuras 2, 5 e 7 em PNG/PDF, CSVs das Figuras 5 e 7 e CSV da Tabela 1 |
| `04_reproduzir_mapas.py` | GeoPackage do recorte, tabela SIDRA 9578 e raster de transições simplificadas do MapBiomas | Mapas das Figuras 1, 3, 4, 6 e 8 em PNG/PDF |
| `02_reproduzir_indicadores_espaciais.py` | GeoPackage do recorte e áreas de cobertura e uso da terra por perfil e ano | `indicadores_espaciais.json`, `proximidade_localidades.csv` e `cobertura_terra_percentuais.csv` |
| `01_coletar_ou_verificar_anm.py` | Endereços oficiais e hashes das versões de 21/08/2026 | Verificação dos arquivos históricos ou download em pasta própria com registro de coleta |

`03_reproduzir_graficos_e_tabela.py --gpkg ARQUIVO --tabelas PASTA` aceita fontes em outra pasta. `04_reproduzir_mapas.py --gpkg ARQUIVO --hierarquia ARQUIVO --transicao ARQUIVO --sidra ARQUIVO` permite informar fontes alternativas. Por padrão, a hierarquia e os demais vetores saem do mesmo GeoPackage. Para um subconjunto dos mapas, use, por exemplo, `--figuras 1 4 8`. O cálculo espacial aceita `--gpkg ARQUIVO --mapbiomas ARQUIVO`.

Os PNGs gerados usam a numeração do artigo e nomes descritivos, como `figura_01_municipios.png` e `figura_05_protocolos.png`. A pasta `figuras/` conserva os arquivos da prova do artigo, identificados como `figura_01.png` a `figura_08.png`. Os gráficos 2, 5 e 7 coincidem pixel a pixel com a prova. Os mapas reproduzem os mestres em 2480 × 1748 px. A exportação do editor usa uma cópia de 2048 × 1444 px para esses mapas.

## Conferências reproduzidas

- Figura 5. O retrato contém 992 processos, dos quais 967 aparecem de 2003 a 2026. A série representa o ano de protocolo dos processos ativos em 21/08/2026.
- Figura 7. As contagens acumulam processos para as 18 localidades. Os pontos dentro de polígonos também integram as contagens de distância. O pareamento das duas tabelas pelas chaves comuns é verificado no código.
- Tabela 1. Foram obtidas as seis situações jurídicas da tabela impressa. A área bruta soma as áreas cadastrais dos processos por grupo, inclusive sobreposições. O total de 2.158.088 ha soma os valores inteiros exibidos nas seis linhas. A soma antes do arredondamento é 2.158.086,88 ha. Essa medida distingue-se da cobertura por união dos polígonos recortados.
- Indicadores espaciais. A união regional cobre 63,8% do recorte no cálculo UTM 23S. A análise encontrou 14 localidades em processos e 18 a até 5 km. Foram verificadas 25 interseções superiores a 0,01 ha no Kalunga do Mimoso, com união de 44.167,62 ha e cobertura de 76,9% do perímetro.
- MapBiomas. As participações das classes são recalculadas a partir das áreas fornecidas por perfil e ano. No perfil ANA 021 × Tocantins, a vegetação natural passa de 84,6% para 70,0% e a pastagem de 13,4% para 24,7% entre 2006 e 2025. As tabulações e os rasters recortados são entradas da reprodução dos produtos. A aquisição nacional e a preparação de todas as camadas SIG fazem parte das etapas anteriores.

## Arquivos dinâmicos da ANM

Para comparar uma cópia histórica com o manifesto da coleta:

```sh
python -B scripts/01_coletar_ou_verificar_anm.py sigmine --verificar CAMINHO_DO_ZIP
python -B scripts/01_coletar_ou_verificar_anm.py cfem --verificar CAMINHO_DO_CSV
```

Os hashes dos dois arquivos originais foram conferidos nesse modo. O modo `--saida CAMINHO` baixa da ANM. O servidor pode fornecer dados atualizados. Use `--aceitar-atualizacao` exclusivamente para uma nova coleta e mantenha seus resultados em outro diretório. A reprodução descrita acima usa o retrato recortado já fornecido no acervo.
