"""Roda todo o estudo e gera tabelas, figuras e um relatório-resumo.

Uso:
    python main.py dados/VRA_2026_10.csv                 # um mês
    python main.py dados/VRA_2026_*.csv --min-voos 4     # vários meses
"""
import argparse
import glob
import json
import math
import os

import experimentos as ex
import graficos as gr
from dados import construir_grafo, ler_voos
from referencia import nome

HUBS_COUTO_2015 = ["SBKP", "SBGR", "SBBR"]  # Viracopos, Guarulhos, Brasília


def tabela_md(df, fmt="{:.2f}"):
    cols = list(df.columns)
    linhas = ["| " + " | ".join(map(str, cols)) + " |",
              "|" + "---|" * len(cols)]
    for _, r in df.iterrows():
        cel = []
        for c in cols:
            v = r[c]
            if isinstance(v, float):
                cel.append("∞" if v == math.inf else fmt.format(v))
            else:
                cel.append(str(v))
        linhas.append("| " + " | ".join(cel) + " |")
    return "\n".join(linhas)


def main():
    p = argparse.ArgumentParser(description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("arquivos", nargs="+", help="CSV(s) do VRA/ANAC (aceita curingas)")
    p.add_argument("--min-voos", type=int, default=4,
                   help="mínimo de voos no período para considerar a rota "
                        "(padrão 4 ≈ semanal em um mês)")
    p.add_argument("--k", type=int, default=10, help="hubs removidos na resiliência")
    p.add_argument("--k-acess", type=int, default=5,
                   help="hubs removidos no teste de acessibilidade")
    p.add_argument("--repeticoes", type=int, default=200,
                   help="rodadas da remoção aleatória")
    p.add_argument("--tipos-linha", default=None,
                   help="filtra por 'Código Tipo Linha' do VRA, ex.: N,R")
    p.add_argument("--ano", type=int, help="filtra a coluna ANO (Dados Estatísticos)")
    p.add_argument("--meses", help="filtra a coluna MES, ex.: 10 ou 1,2,3")
    p.add_argument("--saida", default="resultados")
    a = p.parse_args()

    arquivos = sorted({f for padrao in a.arquivos for f in glob.glob(padrao)})
    if not arquivos:
        p.error("nenhum arquivo encontrado")
    os.makedirs(a.saida, exist_ok=True)
    tipos = a.tipos_linha.split(",") if a.tipos_linha else None

    print(f"Lendo {len(arquivos)} arquivo(s)...")
    meses = [int(x) for x in a.meses.split(",")] if a.meses else None
    pares, info = ler_voos(arquivos, tipos_linha=tipos, ano=a.ano, meses=meses)
    g, info_g = construir_grafo(pares, min_voos=a.min_voos)
    info.update(info_g)
    print(json.dumps(info, indent=2, ensure_ascii=False))

    # 1. descritivas
    est = ex.estatisticas(g)
    print(f"\n|V|={est['vertices']}  |E|={est['arestas']}  "
          f"componentes={est['componentes']}  distância média="
          f"{est['distancia_media']:.2f}  diâmetro={est['diametro']}")
    figs = [gr.distribuicao_graus(est["graus"], a.saida),
            gr.histograma_distancias(est["hist_distancias"], a.saida)]

    # 2. resiliência
    k = min(a.k, g.n_vertices() - 1)
    r_est = ex.resiliencia_dirigida(g, k)
    r_ada = ex.resiliencia_dirigida(g, k, adaptativa=True)
    r_ale = ex.resiliencia_aleatoria(g, k, repeticoes=a.repeticoes)
    couto = ex.remover_especificos(g, HUBS_COUTO_2015)
    top3 = ex.remover_especificos(g, ex.ordem_por_grau(g)[:3])
    for nome_arq, df in [("resiliencia_estatica", r_est),
                         ("resiliencia_adaptativa", r_ada),
                         ("resiliencia_aleatoria", r_ale)]:
        df.to_csv(os.path.join(a.saida, nome_arq + ".csv"), index=False)
    figs += gr.curvas_resiliencia(r_est, r_ada, r_ale, a.saida)

    # 3. acessibilidade
    mat = ex.matriz_capitais(g)
    res_cap = ex.resumo_capitais(mat)
    res_reg = ex.resumo_regioes(res_cap)
    mat.to_csv(os.path.join(a.saida, "matriz_capitais.csv"))
    res_cap.to_csv(os.path.join(a.saida, "acessibilidade_capitais.csv"), index=False)
    res_reg.to_csv(os.path.join(a.saida, "acessibilidade_regioes.csv"))
    figs.append(gr.heatmap_capitais(mat, a.saida))
    figs.append(gr.barras_capitais(res_cap, a.saida))

    ordem = ex.ordem_por_grau(g)
    k2 = min(a.k_acess, g.n_vertices() - 1)
    ataque = ex.acessibilidade_sob_ataque(g, k2)
    ataque.to_csv(os.path.join(a.saida, "acessibilidade_sob_ataque.csv"), index=False)
    figs.append(gr.acessibilidade_ataque(ataque, [nome(v) for v in ordem[:k2]], a.saida))
    mat_k = ex.matriz_capitais(g, ordem[:k2])
    figs.append(gr.heatmap_capitais(
        mat_k, a.saida, titulo=f"Voos entre capitais sem os {k2} maiores hubs",
        arquivo="08_matriz_capitais_sem_hubs.png"))

    # relatório
    def fora(r):
        return "; ".join(", ".join(nome(x) for x in c) for c in r["fora_do_maior"]) or "—"

    top = [{"aeroporto": f"{nome(v)} ({v})", "grau": kk} for v, _, kk in est["top_grau"]]
    import pandas as pd
    rel = f"""# Resultados — malha aérea brasileira

Arquivos: {', '.join(os.path.basename(x) for x in arquivos)}
Limiar de rota: ≥ {a.min_voos} voos no período (soma dos dois sentidos).

## Filtragem
```
{json.dumps(info, indent=2, ensure_ascii=False)}
```

## 1. Estrutura
| métrica | valor |
|---|---|
| aeroportos (vértices) | {est['vertices']} |
| rotas não dirigidas (arestas) | {est['arestas']} |
| pares dirigidos (arcos) | {info['arcos_dirigidos']} |
| densidade | {est['densidade']:.4f} |
| grau médio | {est['grau_medio']:.2f} |
| grau máximo | {est['grau_maximo']} |
| componentes conexos | {est['componentes']} |
| distância média (voos) | {est['distancia_media']:.2f} |
| diâmetro | {est['diametro']} |

Couto et al. (2015), out/2013: 120 aeroportos, 726 conexões dirigidas, ~3 voos em média, rede conexa.

### Aeroportos de maior grau
{tabela_md(pd.DataFrame(top))}

## 2. Resiliência
**Remoção dos 3 hubs de Couto et al. (Viracopos, Guarulhos, Brasília):**
{couto['componentes']} componentes; tamanhos {couto['tamanhos'][:10]}; ausentes no grafo: {couto['ausentes_no_grafo'] or '—'}.
Fora do maior componente: {fora(couto)}

**Remoção dos 3 maiores graus atuais ({', '.join(nome(x) for x in top3['removidos'])}):**
{top3['componentes']} componentes; tamanhos {top3['tamanhos'][:10]}.
Fora do maior componente: {fora(top3)}

### Remoção estática por grau
{tabela_md(r_est.fillna(''))}

### Remoção adaptativa por grau
{tabela_md(r_ada.fillna(''))}

### Remoção aleatória ({a.repeticoes} rodadas)
{tabela_md(r_ale)}

## 3. Acessibilidade das capitais
### Por região
{tabela_md(res_reg.reset_index())}

### Por capital
{tabela_md(res_cap.sort_values('media_voos'))}

### Sob remoção dos hubs ({', '.join(nome(v) for v in ordem[:k2])})
{tabela_md(ataque)}

## Figuras
""" + "\n".join(f"- {os.path.basename(f)}" for f in figs) + "\n"
    with open(os.path.join(a.saida, "relatorio.md"), "w", encoding="utf-8") as f:
        f.write(rel)
    print(f"\nPronto. Resultados em {a.saida}/ (relatorio.md + figuras + CSVs)")


if __name__ == "__main__":
    main()
