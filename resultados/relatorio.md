# Resultados — malha aérea brasileira

Arquivos: VRA_202610.csv
Limiar de rota: ≥ 4 voos no período (soma dos dois sentidos).

## Filtragem
```
{
  "linhas_lidas": 87130,
  "apos_filtro_situacao": 84465,
  "tipo_linha=N": 68667,
  "tipo_linha=I": 13144,
  "tipo_linha=G": 1557,
  "tipo_linha=C": 1097,
  "voos_domesticos": 70028,
  "voos_internacionais_descartados": 14437,
  "arcos_dirigidos": 861,
  "pares_descartados_limiar": 93
}
```

## 1. Estrutura
| métrica | valor |
|---|---|
| aeroportos (vértices) | 144 |
| rotas não dirigidas (arestas) | 441 |
| pares dirigidos (arcos) | 861 |
| densidade | 0.0428 |
| grau médio | 6.12 |
| grau máximo | 67 |
| componentes conexos | 1 |
| distância média (voos) | 2.52 |
| diâmetro | 4 |

Couto et al. (2015), out/2013: 120 aeroportos, 726 conexões dirigidas, ~3 voos em média, rede conexa.

### Aeroportos de maior grau
| aeroporto | grau |
|---|---|
| Viracopos (SBKP) | 67 |
| Confins (SBCF) | 61 |
| Guarulhos (SBGR) | 60 |
| Congonhas (SBSP) | 43 |
| Brasília (SBBR) | 39 |
| Recife (SBRF) | 32 |
| Galeão (SBGL) | 30 |
| Manaus (SBEG) | 27 |
| Salvador (SBSV) | 27 |
| Belém (SBBE) | 20 |
| Curitiba (SBCT) | 19 |
| Fortaleza (SBFZ) | 19 |
| Porto Alegre (SBPA) | 16 |
| Cuiabá (SBCY) | 15 |
| Maceió (SBMO) | 14 |

## 2. Resiliência
**Remoção dos 3 hubs de Couto et al. (Viracopos, Guarulhos, Brasília):**
12 componentes; tamanhos [129, 2, 1, 1, 1, 1, 1, 1, 1, 1]; ausentes no grafo: —.
Fora do maior componente: Franca, SNBA; Araraquara; Corumbá; Dourados; Jaguaruna; Passo Fundo; São Carlos; Marília; Ponta Porã; Rondonópolis; Sorriso

**Remoção dos 3 maiores graus atuais (Viracopos, Confins, Guarulhos):**
28 componentes; tamanhos [113, 2, 1, 1, 1, 1, 1, 1, 1, 1].
Fora do maior componente: Franca, SNBA; Araraquara; Araxá; Pampulha; Gov. Valadares; Ipatinga; Jericoacoara; Uberaba; Varginha; Diamantina; Divinópolis; SNJM; São João del-Rei; SNLN; Patos de Minas; SNSS; Teófilo Otoni; Paracatu; Corumbá; Dourados; Jaguaruna; Passo Fundo; São Carlos; Marília; Ponta Porã; Rondonópolis; Sorriso

### Remoção estática por grau
| k | removido | componentes | maior_componente | frac_maior | isolados | nome |
|---|---|---|---|---|---|---|
| 0 | - | 1 | 144 | 1.00 | 0 |  |
| 1 | SBKP | 8 | 135 | 0.94 | 6 | Viracopos |
| 2 | SBCF | 22 | 120 | 0.83 | 20 | Confins |
| 3 | SBGR | 28 | 113 | 0.78 | 26 | Guarulhos |
| 4 | SBSP | 37 | 103 | 0.72 | 35 | Congonhas |
| 5 | SBBR | 37 | 102 | 0.71 | 35 | Brasília |
| 6 | SBRF | 42 | 94 | 0.65 | 38 | Recife |
| 7 | SBGL | 45 | 90 | 0.62 | 41 | Galeão |
| 8 | SBEG | 56 | 75 | 0.52 | 49 | Manaus |
| 9 | SBSV | 66 | 64 | 0.44 | 59 | Salvador |
| 10 | SBBE | 73 | 52 | 0.36 | 62 | Belém |

### Remoção adaptativa por grau
| k | removido | componentes | maior_componente | frac_maior | isolados | nome |
|---|---|---|---|---|---|---|
| 0 | - | 1 | 144 | 1.00 | 0 |  |
| 1 | SBKP | 8 | 135 | 0.94 | 6 | Viracopos |
| 2 | SBCF | 22 | 120 | 0.83 | 20 | Confins |
| 3 | SBGR | 28 | 113 | 0.78 | 26 | Guarulhos |
| 4 | SBSP | 37 | 103 | 0.72 | 35 | Congonhas |
| 5 | SBBR | 37 | 102 | 0.71 | 35 | Brasília |
| 6 | SBRF | 42 | 94 | 0.65 | 38 | Recife |
| 7 | SBGL | 45 | 90 | 0.62 | 41 | Galeão |
| 8 | SBEG | 56 | 75 | 0.52 | 49 | Manaus |
| 9 | SBSV | 66 | 64 | 0.44 | 59 | Salvador |
| 10 | SBBE | 73 | 52 | 0.36 | 62 | Belém |

### Remoção aleatória (200 rodadas)
| k | componentes | componentes_dp | frac_maior | frac_maior_dp |
|---|---|---|---|---|
| 0.00 | 1.00 | 0.00 | 1.00 | 0.00 |
| 1.00 | 1.44 | 1.94 | 0.99 | 0.02 |
| 2.00 | 2.00 | 2.88 | 0.98 | 0.02 |
| 3.00 | 2.34 | 3.32 | 0.97 | 0.03 |
| 4.00 | 2.60 | 3.43 | 0.96 | 0.03 |
| 5.00 | 3.02 | 3.64 | 0.95 | 0.03 |
| 6.00 | 3.33 | 3.76 | 0.94 | 0.03 |
| 7.00 | 3.57 | 3.96 | 0.93 | 0.03 |
| 8.00 | 4.12 | 4.35 | 0.92 | 0.04 |
| 9.00 | 4.30 | 4.42 | 0.91 | 0.04 |
| 10.00 | 4.66 | 4.53 | 0.90 | 0.04 |

## 3. Acessibilidade das capitais
### Por região
| regiao | capitais | media_voos | max_voos | diretos_medio | eficiencia |
|---|---|---|---|---|---|
| Norte | 7 | 1.77 | 2.00 | 6.00 | 0.62 |
| Nordeste | 9 | 1.62 | 2.00 | 9.89 | 0.69 |
| Centro-Oeste | 4 | 1.56 | 2.00 | 11.50 | 0.72 |
| Sudeste | 4 | 1.27 | 2.00 | 19.00 | 0.87 |
| Sul | 3 | 1.73 | 2.00 | 7.00 | 0.63 |

### Por capital
| capital | uf | regiao | media_voos | max_voos | diretos | inalcancaveis | eficiencia |
|---|---|---|---|---|---|---|---|
| São Paulo | SP | Sudeste | 1.00 | 1.00 | 26 | 0 | 1.00 |
| Brasília | DF | Centro-Oeste | 1.00 | 1.00 | 26 | 0 | 1.00 |
| Belo Horizonte | MG | Sudeste | 1.08 | 2.00 | 24 | 0 | 0.96 |
| Rio de Janeiro | RJ | Sudeste | 1.23 | 2.00 | 20 | 0 | 0.88 |
| Recife | PE | Nordeste | 1.35 | 2.00 | 17 | 0 | 0.83 |
| Salvador | BA | Nordeste | 1.42 | 2.00 | 15 | 0 | 0.79 |
| Fortaleza | CE | Nordeste | 1.58 | 2.00 | 11 | 0 | 0.71 |
| Manaus | AM | Norte | 1.58 | 2.00 | 11 | 0 | 0.71 |
| Goiânia | GO | Centro-Oeste | 1.62 | 2.00 | 10 | 0 | 0.69 |
| Maceió | AL | Nordeste | 1.65 | 2.00 | 9 | 0 | 0.67 |
| Belém | PA | Norte | 1.65 | 2.00 | 9 | 0 | 0.67 |
| São Luís | MA | Nordeste | 1.65 | 2.00 | 9 | 0 | 0.67 |
| Porto Alegre | RS | Sul | 1.69 | 2.00 | 8 | 0 | 0.65 |
| Natal | RN | Nordeste | 1.69 | 2.00 | 8 | 0 | 0.65 |
| Porto Velho | RO | Norte | 1.73 | 2.00 | 7 | 0 | 0.63 |
| Teresina | PI | Nordeste | 1.73 | 2.00 | 7 | 0 | 0.63 |
| Curitiba | PR | Sul | 1.73 | 2.00 | 7 | 0 | 0.63 |
| João Pessoa | PB | Nordeste | 1.73 | 2.00 | 7 | 0 | 0.63 |
| Florianópolis | SC | Sul | 1.77 | 2.00 | 6 | 0 | 0.62 |
| Cuiabá | MT | Centro-Oeste | 1.77 | 2.00 | 6 | 0 | 0.62 |
| Aracaju | SE | Nordeste | 1.77 | 2.00 | 6 | 0 | 0.62 |
| Vitória | ES | Sudeste | 1.77 | 2.00 | 6 | 0 | 0.62 |
| Rio Branco | AC | Norte | 1.81 | 2.00 | 5 | 0 | 0.60 |
| Palmas | TO | Norte | 1.85 | 2.00 | 4 | 0 | 0.58 |
| Campo Grande | MS | Centro-Oeste | 1.85 | 2.00 | 4 | 0 | 0.58 |
| Boa Vista | RR | Norte | 1.88 | 2.00 | 3 | 0 | 0.56 |
| Macapá | AP | Norte | 1.88 | 2.00 | 3 | 0 | 0.56 |

### Sob remoção dos hubs (Viracopos, Confins, Guarulhos, Congonhas, Brasília)
| k | regiao | eficiencia | media_voos | inalcancaveis |
|---|---|---|---|---|
| 0 | Centro-Oeste | 0.72 | 1.56 | 0 |
| 0 | Nordeste | 0.69 | 1.62 | 0 |
| 0 | Norte | 0.62 | 1.77 | 0 |
| 0 | Sudeste | 0.87 | 1.27 | 0 |
| 0 | Sul | 0.63 | 1.73 | 0 |
| 1 | Centro-Oeste | 0.72 | 1.56 | 0 |
| 1 | Nordeste | 0.69 | 1.62 | 0 |
| 1 | Norte | 0.62 | 1.77 | 0 |
| 1 | Sudeste | 0.87 | 1.27 | 0 |
| 1 | Sul | 0.63 | 1.73 | 0 |
| 2 | Centro-Oeste | 0.68 | 1.58 | 4 |
| 2 | Nordeste | 0.65 | 1.64 | 9 |
| 2 | Norte | 0.58 | 1.79 | 7 |
| 2 | Sudeste | 0.60 | 1.35 | 29 |
| 2 | Sul | 0.60 | 1.76 | 3 |
| 3 | Centro-Oeste | 0.68 | 1.58 | 4 |
| 3 | Nordeste | 0.65 | 1.65 | 9 |
| 3 | Norte | 0.57 | 1.82 | 7 |
| 3 | Sudeste | 0.56 | 1.44 | 29 |
| 3 | Sul | 0.60 | 1.76 | 3 |
| 4 | Centro-Oeste | 0.67 | 1.60 | 4 |
| 4 | Nordeste | 0.64 | 1.67 | 9 |
| 4 | Norte | 0.57 | 1.82 | 7 |
| 4 | Sudeste | 0.47 | 1.54 | 27 |
| 4 | Sul | 0.58 | 1.79 | 3 |
| 5 | Centro-Oeste | 0.51 | 2.12 | 3 |
| 5 | Nordeste | 0.59 | 1.87 | 9 |
| 5 | Norte | 0.47 | 2.35 | 7 |
| 5 | Sudeste | 0.44 | 1.70 | 26 |
| 5 | Sul | 0.52 | 2.09 | 3 |

## Figuras
- 01_distribuicao_graus.png
- 02_distancias.png
- 03_resiliencia_componentes.png
- 04_resiliencia_maior_componente.png
- 05_matriz_capitais.png
- 06_acessibilidade_capitais.png
- 07_acessibilidade_sob_ataque.png
- 08_matriz_capitais_sem_hubs.png
