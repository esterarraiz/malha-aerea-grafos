"""Figuras dimensionadas para slides 16:9 (texto legível no projetor).

Uso (da pasta apresentacao/):
    python figuras_slides.py ../malha_aerea ../malha_aerea/dados/VRA_202610.csv
"""
import math
import os
import sys

sys.path.insert(0, os.path.abspath(sys.argv[1]))

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import ListedColormap

import experimentos as ex
from dados import construir_grafo, ler_voos
from referencia import CAPITAIS, REGIOES, nome

SERIES = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac"]
COR_REGIAO = dict(zip(REGIOES, SERIES))
TINTA, TINTA2, GRADE = "#191919", "#555555", "#e6e6e6"
AZUL_SEQ = ["#cce3fd", "#84b9f3", "#338ced", "#1757ac", "#0e3d7e"]
CINZA_NEUTRO = "#b8b8b8"

plt.rcParams.update({
    "font.size": 13, "axes.labelsize": 13, "xtick.labelsize": 12,
    "ytick.labelsize": 12, "legend.fontsize": 12,
    "axes.edgecolor": TINTA2, "axes.labelcolor": TINTA2,
    "xtick.color": TINTA2, "ytick.color": TINTA2, "text.color": TINTA,
    "axes.spines.top": False, "axes.spines.right": False,
    "axes.grid": True, "grid.color": GRADE, "grid.linewidth": 0.8,
    "axes.axisbelow": True, "legend.frameon": False,
    "savefig.dpi": 220, "savefig.bbox": "tight",
})

OUT = "figuras"
os.makedirs(OUT, exist_ok=True)

pares, _ = ler_voos(sys.argv[2])
g, _ = construir_grafo(pares, min_voos=4)
est = ex.estatisticas(g)
ordem = ex.ordem_por_grau(g)


def salvar(fig, arq):
    fig.savefig(os.path.join(OUT, arq))
    plt.close(fig)
    print("ok", arq)


# 1. estrutura: CCDF do grau + distâncias --------------------------------
fig, (a1, a2) = plt.subplots(1, 2, figsize=(9, 3.4))
ks = np.array(sorted(est["graus"].values()))
vals = np.unique(ks)
a1.loglog(vals, [(ks >= k).mean() for k in vals], "o", color=SERIES[0], ms=7,
          markeredgecolor="white", markeredgewidth=1)
a1.set_xlabel("grau k")
a1.set_ylabel("P(K ≥ k)")
hist = est["hist_distancias"]
tot = sum(hist.values())
xs = list(hist)
ys = [100 * hist[x] / tot for x in xs]
a2.bar(xs, ys, color=SERIES[0], width=0.6)
for x, y in zip(xs, ys):
    a2.text(x, y + 1.5, f"{y:.0f}%", ha="center", fontsize=12)
a2.set_xticks(xs)
a2.set_xlabel("nº mínimo de voos entre aeroportos")
a2.set_ylabel("% dos pares")
a2.set_ylim(0, 58)
a2.grid(axis="x", visible=False)
fig.tight_layout(w_pad=3)
salvar(fig, "s_estrutura.png")

# 2. resiliência -----------------------------------------------------------
r_est = ex.resiliencia_dirigida(g, 10)
r_ale = ex.resiliencia_aleatoria(g, 10, repeticoes=200)
fig, (a1, a2) = plt.subplots(1, 2, figsize=(9, 3.4))
for ax, col, rot in [(a1, "componentes", "componentes conexos"),
                     (a2, "frac_maior", "fração no maior componente")]:
    ax.plot(r_est["k"], r_est[col], color=SERIES[0], lw=2.2, marker="o", ms=6,
            markeredgecolor="white", label="ataque aos hubs (maior grau)")
    ax.plot(r_ale["k"], r_ale[col], color=SERIES[2], lw=2.2, marker="^", ms=6,
            markeredgecolor="white", label="falhas aleatórias (média)")
    ax.set_xlabel("aeroportos removidos")
    ax.set_ylabel(rot)
    ax.set_xticks(range(0, 11, 2))
a2.set_ylim(0, 1.05)
a2.set_yticks([0, .25, .5, .75, 1], ["0%", "25%", "50%", "75%", "100%"])
h, l = a1.get_legend_handles_labels()
fig.legend(h, l, loc="upper center", ncol=2, bbox_to_anchor=(0.5, 1.08))
fig.tight_layout(w_pad=3)
salvar(fig, "s_resiliencia.png")

# 3. acessibilidade por capital (colunas por UF) --------------------------
res = ex.resumo_capitais(ex.matriz_capitais(g)).sort_values("media_voos")
fig, ax = plt.subplots(figsize=(9.5, 3.3))
x = np.arange(len(res))
ax.bar(x, res["media_voos"], color=[COR_REGIAO[r] for r in res["regiao"]],
       width=0.72)
ax.set_xticks(x, res["uf"], fontsize=11)
ax.set_ylabel("média de voos até\nas outras capitais")
ax.set_ylim(0.8, 2.0)
ax.grid(axis="x", visible=False)
hs = [plt.Rectangle((0, 0), 1, 1, color=COR_REGIAO[r]) for r in REGIOES]
ax.legend(hs, REGIOES, ncol=5, loc="upper center", bbox_to_anchor=(0.5, 1.2),
          handlelength=1)
salvar(fig, "s_capitais.png")

# 4. Norte antes x depois (linhas = capitais do Norte) --------------------
norte = [c for c in CAPITAIS if CAPITAIS[c][1] == "Norte"]
colunas = [c for r in REGIOES for c in CAPITAIS if CAPITAIS[c][1] == r]
m0 = ex.matriz_capitais(g)
m5 = ex.matriz_capitais(g, ordem[:5])
fig, axs = plt.subplots(2, 1, figsize=(9.5, 4.3), sharex=True)
cmap = ListedColormap(AZUL_SEQ[:4])
cmap.set_bad("white")
for ax, m, tit in [(axs[0], m0, "malha completa"),
                   (axs[1], m5, "sem os 5 maiores hubs")]:
    v = m.loc[norte, colunas].to_numpy(dtype=float)
    exib = np.where(np.isfinite(v), v, np.nan)
    for i, c in enumerate(norte):
        exib[i, colunas.index(c)] = np.nan
    ax.imshow(exib, cmap=cmap, vmin=0.5, vmax=4.5, aspect="auto")
    for i in range(len(norte)):
        for j in range(len(colunas)):
            if norte[i] == colunas[j]:
                continue
            val = v[i, j]
            txt = "—" if np.isnan(val) else ("×" if val == math.inf else str(int(val)))
            ax.text(j, i, txt, ha="center", va="center", fontsize=9,
                    color="white" if np.isfinite(val) and val >= 3 else TINTA)
    ax.set_yticks(range(len(norte)), [CAPITAIS[c][0] for c in norte], fontsize=11)
    ax.set_title(tit, fontsize=12, loc="left", color=TINTA2)
    ax.grid(False)
    pos = 0
    for r in REGIOES:
        pos += sum(1 for c in colunas if CAPITAIS[c][1] == r)
        if pos < len(colunas):
            ax.axvline(pos - 0.5, color="white", lw=2.5)
axs[1].set_xticks(range(len(colunas)), [CAPITAIS[c][0] for c in colunas],
                  fontsize=10)
fig.tight_layout(h_pad=0.8)
salvar(fig, "s_norte_matriz.png")

# 5. eficiência por região sob ataque -------------------------------------
at = ex.acessibilidade_sob_ataque(g, 5)
fig, ax = plt.subplots(figsize=(6.0, 3.7))
for r in REGIOES:
    sub = at[at["regiao"] == r]
    destaque = r == "Norte"
    ax.plot(sub["k"], sub["media_voos"], color=COR_REGIAO[r],
            lw=3 if destaque else 1.8, marker="o", ms=7 if destaque else 5,
            markeredgecolor="white", label=r)
ax.set_xticks(range(6), ["0"] + [f"−{nome(v)}" for v in ordem[:5]],
              fontsize=11, rotation=25, ha="right")
ax.set_ylabel("média de voos entre capitais")
ax.set_xlabel("hubs removidos (cumulativo)")
ax.legend(loc="lower center", ncol=3, bbox_to_anchor=(0.5, 1.0),
          handlelength=1.5, columnspacing=1)
salvar(fig, "s_norte_ataque.png")
