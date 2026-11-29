# Dados e scripts do estudo sobre transição energética, mineração e territórios quilombolas na sub-bacia do rio Paranã

**Português** · [English](en/README.md)

Acervo de reprodução do estudo da porção tocantinense da sub-bacia ANA/DNAEE 021. Versão 1.1.0, 2026. A versão 1.1.0 torna o acervo bilíngue: a edição em português continua na raiz e a edição em inglês está em [en/](en/). Dados, métodos e resultados da versão 1.0.0 não mudaram.

**Autores:** Kellen Lagares Ferreira Silva, Claudete Manoel, Douglas Rangel Batista Monteiro, Milena Cristina Azevedo Gloria e Pedro Igor Galvão Gomes.

**Citação:** LAGARES FERREIRA SILVA, Kellen et al. **Dados e scripts do estudo sobre transição energética, mineração e territórios quilombolas na sub-bacia do rio Paranã**. Versão 1.1.0. Zenodo, 2026. [DOI 10.5281/zenodo.24576684](https://doi.org/10.5281/zenodo.24576684).

## Organização

| Pasta | Conteúdo |
|---|---|
| [dados/](dados/) | Recortes vetoriais em GeoPackage e GeoJSON, recortes raster de 30 m do MapBiomas e tabelas de análise em CSV ou JSON |
| [fontes/](fontes/) | Catálogo com fontes oficiais, links de download, edição, datas, relação com os recortes e hashes dos originais disponíveis, além da matriz bibliográfica |
| [scripts/](scripts/) | Rotinas numeradas de aquisição e checagem da ANM, cálculos, gráficos, tabela e mapas |
| [figuras/](figuras/) | Oito figuras do artigo, acompanhadas das legendas e fontes |
| [en/](en/) | Edição em inglês: documentação, scripts 03, 04 e 06 com rótulos em inglês, as oito figuras em inglês e cinco figuras novas do artigo em inglês sobre minerais críticos (`en/figures/exis/`) |
| [SHA256SUMS.txt](SHA256SUMS.txt) | SHA-256 de cada arquivo do acervo |

## Tratamento dos dados

1. **Delimitação.** O limite da sub-bacia 021 da ANA/DNAEE foi intersectado com o limite estadual do Tocantins. A malha do IBGE identifica os 17 municípios completos e seus recortes. A bacia T3 da SEPLAN-TO é um recorte complementar para a comparação de cobertura da terra.
2. **Mineração.** Os processos ativos do SIGMINE foram coletados em 21 de agosto de 2026, verificados e recortados em SIRGAS 2000/UTM 23S. O cálculo de cobertura usa a união dos polígonos. A área bruta da Tabela 1 usa os registros cadastrais, que podem se sobrepor. A CFEM de janeiro de 2022 a agosto de 2026 está agregada por substância.
3. **Territórios e saneamento.** A análise cruzou os polígonos minerários com 18 localidades censitárias quilombolas e o perímetro oficial identificado, usando incidência e distâncias de 5 e 10 km. As tabulações do Censo 2022 distinguem dados dos municípios completos e dos territórios oficialmente delimitados. Os agravos à saúde foram examinados por revisão qualitativa da literatura.
4. **Cobertura da terra.** As tabulações do MapBiomas, Coleção 11, comparam 2006, 2016 e 2025. Os recortes raster preservam as transições de 2006 a 2025. As estatísticas de entorno referem-se às uniões dos círculos de 1 km e 2 km em torno das localidades, com áreas de células calculadas geodesicamente.
5. **Revisão bibliográfica.** A matriz relaciona as fontes citadas, registra a evidência de conferência e remete às publicações ou aos registros oficiais. A inteligência artificial apoiou a busca bibliográfica e a programação em Python. A seleção documental considerou a pertinência para o estudo.

O arquivo [fontes/catalogo_bases.csv](fontes/catalogo_bases.csv) indica o original de cada conjunto e a camada ou tabela que o representa. Originais nacionais volumosos são referenciados por links oficiais. Bases dinâmicas podem fornecer versões posteriores à coleta. Para replicar os números do artigo, use os recortes versionados deste acervo.

## Reprodução e conferência

A partir da raiz do acervo, em ambiente Python 3.14.2:

```sh
python -m pip install -r requirements.txt
python -B scripts/02_reproduzir_indicadores_espaciais.py
python -B scripts/03_reproduzir_graficos_e_tabela.py
python -B scripts/04_reproduzir_mapas.py
python -B scripts/05_verificar_integridade.py
```

Para as figuras em inglês, inclusive as do artigo sobre minerais críticos, rode `python -B en/scripts/03_reproduzir_graficos_e_tabela.py`, `python -B en/scripts/04_reproduzir_mapas.py` e `python -B en/scripts/06_figures_exis.py`, também a partir da raiz. Os resultados vão para `resultados_reproduzidos/en/`. O script 06 classifica os processos pela associação da substância com tecnologias de baixo carbono: direta (IEA, 2021), indireta ou sem associação identificada, com 237, 84 e 671 processos.

Os três scripts analíticos executam com os arquivos fornecidos e gravam os resultados em `resultados_reproduzidos/`. O [guia dos scripts](scripts/README.md) descreve os arquivos produzidos e como verificar ou baixar os originais da ANM. A reprodução foi testada com os dados deste pacote. Os 992 processos ativos, a cobertura de 63,84% e as 14 localidades com incidência foram conferidos. A leitura espacial indica pressão territorial potencial, e a série histórica usa o ano de protocolo dos processos ativos na data de coleta.

## Exemplos

[Figura 5 — Processos ativos por ano de protocolo e classe de substância](figuras/figura_05.png)

![Processos ativos por ano de protocolo e classe de substância](figuras/figura_05.png)

[Figura 7 — Incidência e proximidade de processos nas localidades quilombolas](figuras/figura_07.png)

![Incidência e proximidade de processos nas localidades quilombolas](figuras/figura_07.png)

## Licenças

Consulte [LICENSE.md](LICENSE.md) e o [catálogo das fontes](fontes/catalogo_bases.csv). O código dos autores usa MIT. A documentação, as figuras e as tabulações autorais são oferecidas sob CC BY 4.0. As fontes de terceiros conservam seus créditos e condições originais.
