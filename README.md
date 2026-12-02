# Resiliência e acessibilidade da malha aérea brasileira

Implementação do estudo, que é uma versão reduzida e atualizada de Couto et al. (2015):

1. **Estrutura**: grau, distância média e diâmetro (efeito mundo pequeno).
2. **Resiliência**: remove sucessivamente os aeroportos de maior grau e conta os componentes conexos com **DFS**. Compara com remoção aleatória.
3. **Acessibilidade**: número mínimo de voos entre as 27 capitais com **BFS**, agregado por região, na malha intacta e sem os principais hubs.

DFS e BFS estão implementadas do zero em `grafo.py`, sobre lista de adjacência, em O(|V|+|E|). A `networkx` só é usada nos testes, para conferir os resultados.

## 1. Obter os dados (ANAC)

Baixe **um mês** do **VRA – Voo Regular Ativo** (CSV), no portal de dados abertos da ANAC:
gov.br/anac → Acesso à informação → Dados abertos → Voos e operações aéreas → Voo Regular Ativo (VRA).

Sugestão: **outubro de 2026** (ou o mês completo mais recente publicado). Outubro permite comparar com a coleta de out/2013 de Couto et al. Salve o arquivo em `dados/`.

Também funciona com o CSV de **Dados Estatísticos do Transporte Aéreo** da ANAC. Nesse caso use `--ano 2026 --meses 10`, porque esse arquivo traz vários anos. Ele também tem os nomes dos aeroportos, o que deixa os rótulos melhores.

## 2. Rodar

```bash
pip install pandas matplotlib          # networkx e pytest só para os testes
python main.py dados/VRA_2026_10.csv   # ou vários: "dados/VRA_2026_*.csv"
```

Tudo vai para `resultados/`:

| arquivo | uso |
|---|---|
| `relatorio.md` | todas as tabelas, pronto para copiar números para o artigo |
| `01_distribuicao_graus.png` | CCDF log-log do grau (hubs, cauda longa) |
| `02_distancias.png` | % de pares por nº mínimo de voos (mundo pequeno) |
| `03_resiliencia_componentes.png` | nº de componentes × hubs removidos |
| `04_resiliencia_maior_componente.png` | fração no maior componente × hubs removidos |
| `05_matriz_capitais.png` | matriz 27×27 de voos mínimos entre capitais |
| `06_acessibilidade_capitais.png` | média de voos por capital, cores por região |
| `07_acessibilidade_sob_ataque.png` | eficiência por região conforme os hubs saem |
| `08_matriz_capitais_sem_hubs.png` | matriz sem os 5 maiores hubs |
| `*.csv` | dados brutos de cada experimento |

Opções úteis: `--min-voos 4` (limiar de rota), `--k 10` (hubs na resiliência), `--k-acess 5`, `--tipos-linha N,R` (filtra o "Código Tipo Linha" do VRA, por exemplo para tirar cargueiros; o relatório mostra a contagem de cada tipo), `--repeticoes 200`.

Testes: `python -m pytest tests -q`. Para testar o pipeline sem os dados reais, rode `python tests/gerar_sintetico.py /tmp/x.csv` e depois `python main.py /tmp/x.csv`. Os dados sintéticos são falsos e servem só para isso.

## Decisões metodológicas (vale justificar no artigo)

- **Grafo não dirigido**: existe aresta {u,v} se houve voo em qualquer sentido, como diz a proposta. O relatório também informa o nº de pares dirigidos, para comparar com as 726 conexões de 2013.
- **Só voos domésticos realizados**: os dois aeródromos têm prefixo ICAO brasileiro (SB, SD, SI, SJ, SN, SS, SW) e a situação é REALIZADO.
- **Limiar de rota**: com `--min-voos 4` (≈ semanal num mês), desvios e voos avulsos não viram aresta. Vale testar com 1 e mostrar que as conclusões se mantêm.
- **Capitais com mais de um aeroporto** (SP: GRU+CGH; RJ: GIG+SDU; BH: CNF+PLU) contam como um ponto só, com BFS multi-fonte. A distância é a do aeroporto mais próximo. A convenção pode ser mudada em `referencia.py`.
- **Remoção estática × adaptativa**: na estática, o ranking de grau é calculado uma vez, no grafo original (igual a Couto et al. / Albert et al.). Na adaptativa, o grau é recalculado após cada remoção. A **remoção aleatória** (média de 200 rodadas) é a linha de base de "falhas", seguindo Albert et al. (2000).
- **Eficiência** = média de 1/d entre capitais, com d = ∞ (inalcançável) contando 0 (Latora & Marchiori, 2001). Assim a acessibilidade pode ser medida mesmo quando o grafo se fragmenta. Quando uma capital-hub é removida (ex.: Brasília), ela sai da média da sua região.
- Também se reproduz o experimento de Couto et al. de remover Viracopos, Guarulhos e Brasília. O resultado é comparado com a remoção dos 3 maiores graus de hoje.

## Mapa da malha (mapa.py)

Precisa de dois arquivos públicos, baixados pelo navegador e salvos em `dados/`:

1. **Estados do Brasil (IBGE)** — salve como `dados/estados.geojson`:
   https://servicodados.ibge.gov.br/api/v3/malhas/paises/BR?formato=application/vnd.geo+json&intrarregiao=UF&qualidade=minima
2. **Coordenadas dos aeroportos (OurAirports)** — salve como `dados/airports.csv`:
   https://davidmegginson.github.io/ourairports-data/airports.csv

```bash
python mapa.py dados/VRA_202610.csv --estados dados/estados.geojson --aeroportos dados/airports.csv
```

Gera em `resultados/`: `09_mapa_malha.png` (malha completa, ponto proporcional ao grau),
`10_mapa_sem_hubs.png` (sem os 3 maiores hubs; em vermelho os aeroportos que se desconectam, via DFS)
e `11_mapa_norte_sem_hubs.png` (voos diretos das capitais do Norte antes e depois da remoção dos 5 maiores hubs, via BFS).
