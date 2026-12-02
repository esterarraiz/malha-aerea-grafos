"""Experimentos do trabalho.

1. Estatísticas descritivas (grau, distância média, diâmetro).
2. Resiliência: remoção sucessiva dos aeroportos de maior grau e contagem de
   componentes conexos (DFS). Comparada com remoção aleatória.
3. Acessibilidade: número mínimo de voos entre capitais (BFS), agregado por
   região, na malha intacta e após a remoção dos principais hubs.
"""
import math
import random
from statistics import mean, pstdev

import pandas as pd

from referencia import CAPITAIS, REGIOES, nome


# ------------------------------------------------------------- 1. descritivas
def estatisticas(g):
    n, m = g.n_vertices(), g.n_arestas()
    graus = g.graus()
    comps = g.componentes_conexos()
    # Distâncias: BFS a partir de cada vértice, O(|V|(|V|+|E|)).
    soma, pares, diametro = 0, 0, 0
    hist_dist = {}
    for v in g.vertices():
        for w, d in g.bfs(v).items():
            if w != v:
                soma += d
                pares += 1
                diametro = max(diametro, d)
                hist_dist[d] = hist_dist.get(d, 0) + 1
    ranking = sorted(graus.items(), key=lambda kv: (-kv[1], kv[0]))
    return {
        "vertices": n,
        "arestas": m,
        "densidade": 2 * m / (n * (n - 1)) if n > 1 else 0,
        "grau_medio": 2 * m / n if n else 0,
        "grau_maximo": ranking[0][1] if ranking else 0,
        "componentes": len(comps),
        "maior_componente": len(comps[0]) if comps else 0,
        "distancia_media": soma / pares if pares else float("nan"),
        "diametro": diametro,
        "hist_distancias": dict(sorted(hist_dist.items())),
        "top_grau": [(v, nome(v), k) for v, k in ranking[:15]],
        "graus": graus,
    }


# ------------------------------------------------------------ 2. resiliência
def _medir(g, n_original):
    comps = g.componentes_conexos()
    return {
        "componentes": len(comps),
        "maior_componente": len(comps[0]) if comps else 0,
        "frac_maior": (len(comps[0]) / n_original) if comps else 0.0,
        "isolados": sum(1 for c in comps if len(c) == 1),
    }


def ordem_por_grau(g):
    return [v for v, _ in sorted(g.graus().items(), key=lambda kv: (-kv[1], kv[0]))]


def resiliencia_dirigida(g, k_max, adaptativa=False):
    """Remove, um a um, o aeroporto de maior grau.

    estática: ranking de grau calculado uma vez, no grafo original;
    adaptativa: o grau é recalculado após cada remoção.
    """
    n0 = g.n_vertices()
    h = g.copia()
    ordem = ordem_por_grau(g)
    linhas = [{"k": 0, "removido": "-", **_medir(h, n0)}]
    for k in range(1, k_max + 1):
        alvo = ordem_por_grau(h)[0] if adaptativa else ordem[k - 1]
        h.remover_vertice(alvo)
        linhas.append({"k": k, "removido": alvo, "nome": nome(alvo),
                       **_medir(h, n0)})
    return pd.DataFrame(linhas)


def resiliencia_aleatoria(g, k_max, repeticoes=200, semente=42):
    """Remoção aleatória (falhas não direcionadas), média de várias rodadas."""
    rng = random.Random(semente)
    n0 = g.n_vertices()
    resultados = {k: [] for k in range(k_max + 1)}
    for _ in range(repeticoes):
        h = g.copia()
        ordem = rng.sample(g.vertices(), k_max)
        resultados[0].append(_medir(h, n0))
        for k, v in enumerate(ordem, start=1):
            h.remover_vertice(v)
            resultados[k].append(_medir(h, n0))
    linhas = []
    for k, rs in resultados.items():
        linhas.append({
            "k": k,
            "componentes": mean(r["componentes"] for r in rs),
            "componentes_dp": pstdev(r["componentes"] for r in rs),
            "frac_maior": mean(r["frac_maior"] for r in rs),
            "frac_maior_dp": pstdev(r["frac_maior"] for r in rs),
        })
    return pd.DataFrame(linhas)


def remover_especificos(g, aeroportos):
    """Remove um conjunto fixo (ex.: os três hubs de Couto et al. 2015) e
    descreve os componentes que sobram."""
    presentes = [a for a in aeroportos if a in g.adj]
    h = g.sem_vertices(presentes)
    comps = h.componentes_conexos()
    return {
        "removidos": presentes,
        "ausentes_no_grafo": [a for a in aeroportos if a not in g.adj],
        "componentes": len(comps),
        "tamanhos": [len(c) for c in comps],
        "fora_do_maior": [sorted(c) for c in comps[1:]],
    }


# ---------------------------------------------------------- 3. acessibilidade
def matriz_capitais(g, removidos=()):
    """Matriz capital x capital com o número mínimo de voos (BFS multi-fonte
    a partir dos aeroportos de cada capital). inf = inalcançável;
    NaN = a capital não tem aeroporto no grafo (ou foi removida)."""
    h = g.sem_vertices(removidos) if removidos else g
    nomes = list(CAPITAIS)
    mat = pd.DataFrame(float("nan"), index=nomes, columns=nomes)
    for a in nomes:
        fontes = [x for x in CAPITAIS[a][2] if x in h.adj]
        if not fontes:
            continue
        dist = h.bfs(fontes)
        for b in nomes:
            alvos = [x for x in CAPITAIS[b][2] if x in h.adj]
            if not alvos:
                continue
            ds = [dist[x] for x in alvos if x in dist]
            mat.loc[a, b] = min(ds) if ds else math.inf
    return mat


def resumo_capitais(mat):
    """Por capital: média de voos até as demais, máximo, nº de capitais com
    voo direto, nº inalcançáveis e eficiência (média de 1/d; inalcançável
    conta 0, o que permite comparar grafos desconexos)."""
    linhas = []
    for a in mat.index:
        if mat.loc[a].isna().all():
            continue
        ds = [mat.loc[a, b] for b in mat.columns
              if b != a and not pd.isna(mat.loc[a, b])]
        alc = [d for d in ds if d != math.inf]
        linhas.append({
            "capital": a, "uf": CAPITAIS[a][0], "regiao": CAPITAIS[a][1],
            "media_voos": mean(alc) if alc else math.nan,
            "max_voos": max(alc) if alc else math.nan,
            "diretos": sum(1 for d in alc if d == 1),
            "inalcancaveis": len(ds) - len(alc),
            "eficiencia": mean((1 / d) if d != math.inf else 0 for d in ds) if ds else 0,
        })
    return pd.DataFrame(linhas)


def resumo_regioes(resumo):
    agg = resumo.groupby("regiao").agg(
        capitais=("capital", "count"),
        media_voos=("media_voos", "mean"),
        max_voos=("max_voos", "max"),
        diretos_medio=("diretos", "mean"),
        eficiencia=("eficiencia", "mean"),
    )
    return agg.reindex([r for r in REGIOES if r in agg.index])


def acessibilidade_sob_ataque(g, k_max):
    """Eficiência média das capitais de cada região após remover os k
    aeroportos de maior grau (ranking estático)."""
    ordem = ordem_por_grau(g)
    linhas = []
    for k in range(k_max + 1):
        res = resumo_capitais(matriz_capitais(g, ordem[:k]))
        for regiao, sub in res.groupby("regiao"):
            linhas.append({"k": k, "regiao": regiao,
                           "eficiencia": sub["eficiencia"].mean(),
                           "media_voos": sub["media_voos"].mean(),
                           "inalcancaveis": sub["inalcancaveis"].sum()})
    return pd.DataFrame(linhas)
