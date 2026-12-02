"""Figuras para o artigo e os slides (PNG, 200 dpi, fontes grandes)."""
import math
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import ListedColormap

from referencia import CAPITAIS, REGIOES

SERIES = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac"]
COR_REGIAO = dict(zip(REGIOES, SERIES))
TINTA, TINTA2, GRADE = "#191919", "#666666", "#e6e6e6"
AZUL_SEQ = ["#cce3fd", "#84b9f3", "#338ced", "#1757ac", "#0e3d7e"]

plt.rcParams.update({
    "font.size": 12, "axes.titlesize": 14, "axes.labelsize": 12,
    "axes.edgecolor": TINTA2, "axes.labelcolor": TINTA2,
    "xtick.color": TINTA2, "ytick.color": TINTA2, "text.color": TINTA,
    "axes.spines.top": False, "axes.spines.right": False,
    "axes.grid": True, "grid.color": GRADE, "grid.linewidth": 0.8,
    "axes.axisbelow": True, "legend.frameon": False,
    "savefig.dpi": 200, "savefig.bbox": "tight",
})


def _salvar(fig, pasta, nome):
    caminho = os.path.join(pasta, nome)
    fig.savefig(caminho)
    plt.close(fig)
    return caminho


def distribuicao_graus(graus, pasta):
    """CCDF do grau em escala log-log: P(K >= k)."""
    ks = np.array(sorted(graus.values()))
    valores = np.unique(ks)
    ccdf = [(ks >= k).mean() for k in valores]
    fig, ax = plt.subplots(figsize=(6.5, 4.5))
    ax.loglog(valores, ccdf, "o", color=SERIES[0], ms=6,
              markeredgecolor="white", markeredgewidth=1)
    ax.set_xlabel("grau k (nº de aeroportos com voo direto)")
    ax.set_ylabel("P(K ≥ k)")
    ax.set_title("Distribuição acumulada complementar do grau")
    return _salvar(fig, pasta, "01_distribuicao_graus.png")


def histograma_distancias(hist, pasta):
    fig, ax = plt.subplots(figsize=(6.5, 4.2))
    total = sum(hist.values())
    xs = list(hist)
    ys = [100 * hist[x] / total for x in xs]
    ax.bar(xs, ys, color=SERIES[0], width=0.6)
    for x, y in zip(xs, ys):
        ax.text(x, y + 1, f"{y:.0f}%", ha="center", color=TINTA, fontsize=11)
    ax.set_xticks(xs)
    ax.set_xlabel("número mínimo de voos entre o par de aeroportos")
    ax.set_ylabel("% dos pares")
    ax.set_title("Distância entre pares de aeroportos")
    ax.grid(axis="x", visible=False)
    return _salvar(fig, pasta, "02_distancias.png")


def curvas_resiliencia(est, ada, ale, pasta):
    caminhos = []
    for coluna, rotulo, arquivo in [
        ("componentes", "nº de componentes conexos", "03_resiliencia_componentes.png"),
        ("frac_maior", "fração dos aeroportos no maior componente",
         "04_resiliencia_maior_componente.png"),
    ]:
        fig, ax = plt.subplots(figsize=(7.5, 4.6))
        if list(est["removido"]) == list(ada["removido"]):
            # mesma sequência de remoção: as duas curvas coincidem
            series = [("Maior grau (estático = recalculado)", est, SERIES[0], "o"),
                      ("Aleatória (média de rodadas)", ale, SERIES[2], "^")]
        else:
            series = [("Maior grau (estático)", est, SERIES[0], "o"),
                      ("Maior grau (recalculado)", ada, SERIES[1], "s"),
                      ("Aleatória (média de rodadas)", ale, SERIES[2], "^")]
        for rot, df, cor, mk in series:
            ax.plot(df["k"], df[coluna], color=cor, lw=2, marker=mk, ms=7,
                    markeredgecolor="white", markeredgewidth=1.2, label=rot)
        if coluna == "frac_maior":
            ax.set_ylim(0, 1.05)
        ax.set_xlabel("aeroportos removidos (k)")
        ax.set_ylabel(rotulo)
        ax.set_xticks(est["k"])
        ax.legend(loc="best")
        ax.set_title("Resiliência da malha à remoção de aeroportos")
        caminhos.append(_salvar(fig, pasta, arquivo))
    return caminhos


def heatmap_capitais(mat, pasta, titulo="Número mínimo de voos entre capitais",
                     arquivo="05_matriz_capitais.png"):
    ordem = [c for r in REGIOES for c in CAPITAIS if CAPITAIS[c][1] == r]
    m = mat.loc[ordem, ordem]
    vals = m.to_numpy(dtype=float)
    finitos = vals[np.isfinite(vals)]
    vmax = int(max(finitos.max(), 1)) if finitos.size else 1
    cores = AZUL_SEQ[:vmax] if vmax <= len(AZUL_SEQ) else AZUL_SEQ
    cmap = ListedColormap(cores)
    cmap.set_bad("white")
    exib = np.where(np.isfinite(vals), vals, np.nan)
    np.fill_diagonal(exib, np.nan)
    fig, ax = plt.subplots(figsize=(10.5, 9))
    im = ax.imshow(exib, cmap=cmap, vmin=0.5, vmax=len(cores) + 0.5)
    for i in range(len(ordem)):
        for j in range(len(ordem)):
            v = vals[i, j]
            if i == j:
                continue
            txt = "×" if v == math.inf else ("" if np.isnan(v) else f"{int(v)}")
            escuro = np.isfinite(v) and v >= 3
            ax.text(j, i, txt, ha="center", va="center", fontsize=8,
                    color="white" if escuro else TINTA)
    siglas = [CAPITAIS[c][0] for c in ordem]
    ax.set_xticks(range(len(ordem)), siglas, fontsize=9)
    ax.set_yticks(range(len(ordem)), [f"{c} ({CAPITAIS[c][0]})" for c in ordem],
                  fontsize=9)
    ax.grid(False)
    # separadores entre regiões
    pos = 0
    for r in REGIOES:
        pos += sum(1 for c in ordem if CAPITAIS[c][1] == r)
        if pos < len(ordem):
            ax.axhline(pos - 0.5, color="white", lw=2)
            ax.axvline(pos - 0.5, color="white", lw=2)
    cb = fig.colorbar(im, ax=ax, ticks=range(1, len(cores) + 1), shrink=0.7)
    rotulos = [str(i) for i in range(1, len(cores) + 1)]
    if vmax > len(cores):
        rotulos[-1] = f"≥{len(cores)}"
    cb.ax.set_yticklabels(rotulos)
    cb.set_label("voos (linha/coluna em branco = capital removida)")
    ax.set_title(titulo + "\n(× = inalcançável)")
    return _salvar(fig, pasta, arquivo)


def barras_capitais(resumo, pasta):
    df = resumo.sort_values("media_voos")
    fig, ax = plt.subplots(figsize=(7.5, 8.5))
    cores = [COR_REGIAO[r] for r in df["regiao"]]
    ax.barh(df["capital"], df["media_voos"], color=cores, height=0.7)
    for y, (v, d) in enumerate(zip(df["media_voos"], df["diretos"])):
        ax.text(v + 0.02, y, f"{v:.2f}  ({d} diretas)", va="center",
                fontsize=9, color=TINTA)
    handles = [plt.Rectangle((0, 0), 1, 1, color=COR_REGIAO[r]) for r in REGIOES]
    ax.legend(handles, REGIOES, loc="upper center", ncol=5, fontsize=10,
              bbox_to_anchor=(0.45, -0.07), handlelength=1)
    ax.set_xlabel("média de voos até as outras 26 capitais")
    ax.set_title("Acessibilidade das capitais")
    ax.grid(axis="y", visible=False)
    ax.set_xlim(0, df["media_voos"].max() * 1.35)
    return _salvar(fig, pasta, "06_acessibilidade_capitais.png")


def acessibilidade_ataque(df, ordem_removidos, pasta):
    fig, ax = plt.subplots(figsize=(7.5, 4.6))
    for r in REGIOES:
        sub = df[df["regiao"] == r]
        if sub.empty:
            continue
        ax.plot(sub["k"], sub["eficiencia"], color=COR_REGIAO[r], lw=2,
                marker="o", ms=7, markeredgecolor="white", label=r)
    ks = sorted(df["k"].unique())
    ax.set_xticks(ks, ["0"] + [f"{k}\n−{ordem_removidos[k-1]}" for k in ks[1:]],
                  fontsize=9)
    ax.set_xlabel("hubs removidos (cumulativo)")
    ax.set_ylabel("eficiência média entre capitais\n(média de 1/voos)")
    ax.set_title("Acessibilidade das capitais sob remoção de hubs")
    ax.legend(loc="best")
    return _salvar(fig, pasta, "07_acessibilidade_sob_ataque.png")
