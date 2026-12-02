"""Desenha a malha aérea sobre o mapa do Brasil (só matplotlib).

Precisa de dois arquivos públicos (veja o README):
  - malha dos estados em GeoJSON (IBGE);
  - coordenadas dos aeroportos (airports.csv do OurAirports).

Uso:
    python mapa.py dados/VRA_202610.csv --estados dados/estados.geojson \
        --aeroportos dados/airports.csv --saida resultados
Gera:
    09_mapa_malha.png             malha completa (tamanho = grau)
    10_mapa_sem_hubs.png          sem os 3 maiores hubs; cores = componentes (DFS)
    11_mapa_norte_sem_hubs.png    caminhos mínimos (BFS) das capitais do Norte
"""
import argparse
import csv
import json
import math
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection
from matplotlib.patches import Polygon

import experimentos as ex
from dados import construir_grafo, ler_voos
from referencia import CAPITAIS, nome

AZUL, CINZA_ROTA = "#257de0", "#7f9fbf"
TERRA, BORDA, TINTA = "#f3f1ec", "#c9c4b8", "#191919"
COMP = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17",
        "#6a4ce2", "#ec4647"]
NORTE_UF = {"AC", "AM", "AP", "PA", "RO", "RR", "TO"}

plt.rcParams.update({"font.size": 11, "savefig.dpi": 220,
                     "savefig.bbox": "tight"})


# ---------------------------------------------------------------- leitura
def ler_estados(caminho):
    """Lista de (sigla_ou_id, [anéis]) a partir de um GeoJSON de UFs."""
    gj = json.load(open(caminho, encoding="utf-8"))
    estados = []
    for f in gj["features"]:
        geom = f["geometry"]
        polys = ([geom["coordinates"]] if geom["type"] == "Polygon"
                 else geom["coordinates"])
        aneis = [p[0] for p in polys]  # só o contorno externo
        props = f.get("properties", {})
        cod = (props.get("codarea") or props.get("sigla") or props.get("name")
               or props.get("SIGLA_UF") or "")
        estados.append((str(cod), aneis))
    return estados


def ler_coordenadas(caminho):
    """ICAO -> (lon, lat) a partir do airports.csv do OurAirports
    (ou de qualquer CSV com colunas icao/ident, latitude, longitude)."""
    coords = {}
    with open(caminho, encoding="utf-8") as f:
        for r in csv.DictReader(f):
            lat = r.get("latitude_deg") or r.get("latitude") or r.get("lat")
            lon = r.get("longitude_deg") or r.get("longitude") or r.get("lon")
            if not lat or not lon:
                continue
            for chave in ("ident", "gps_code", "icao_code", "icao"):
                cod = (r.get(chave) or "").strip().upper()
                if len(cod) == 4 and cod not in coords:
                    coords[cod] = (float(lon), float(lat))
    return coords


# ---------------------------------------------------------------- desenho
def base(estados, titulo=None):
    fig, ax = plt.subplots(figsize=(8.5, 8.5))
    for _, aneis in estados:
        for anel in aneis:
            ax.add_patch(Polygon(anel, closed=True, facecolor=TERRA,
                                 edgecolor=BORDA, lw=0.7, zorder=0))
    ax.set_xlim(-74.5, -33.5)
    ax.set_ylim(-34.5, 6)
    ax.set_aspect(1 / math.cos(math.radians(14)))  # equiretangular ajustada
    ax.axis("off")
    if titulo:
        ax.set_title(titulo, fontsize=14, color=TINTA, loc="left")
    return fig, ax


def arco(p, q, curva=0.12, n=20):
    """Linha levemente curva entre dois pontos (deixa a malha mais legível)."""
    (x0, y0), (x1, y1) = p, q
    mx, my = (x0 + x1) / 2, (y0 + y1) / 2
    dx, dy = x1 - x0, y1 - y0
    cx, cy = mx - dy * curva, my + dx * curva
    pts = []
    for i in range(n + 1):
        t = i / n
        pts.append(((1 - t) ** 2 * x0 + 2 * (1 - t) * t * cx + t ** 2 * x1,
                    (1 - t) ** 2 * y0 + 2 * (1 - t) * t * cy + t ** 2 * y1))
    return pts


def desenhar_arestas(ax, g, coords, cor=CINZA_ROTA, alpha=0.35, lw=0.6, z=1):
    segs = [arco(coords[u], coords[v]) for u in g.adj for v in g.adj[u]
            if u < v and u in coords and v in coords]
    ax.add_collection(LineCollection(segs, colors=cor, linewidths=lw,
                                     alpha=alpha, zorder=z))


def rotular(ax, cods, coords, dx=0.5, dy=0.4, peso="bold", tam=10):
    for c in cods:
        if c in coords:
            x, y = coords[c]
            ax.text(x + dx, y + dy, nome(c), fontsize=tam, fontweight=peso,
                    color=TINTA, zorder=6,
                    bbox=dict(boxstyle="round,pad=0.15", fc="white",
                              ec="none", alpha=0.75))


def mapa_completo(g, coords, estados, pasta):
    fig, ax = base(estados)
    desenhar_arestas(ax, g, coords)
    graus = g.graus()
    vs = [v for v in g.adj if v in coords]
    ax.scatter([coords[v][0] for v in vs], [coords[v][1] for v in vs],
               s=[8 + graus[v] * 3.2 for v in vs], color=AZUL,
               edgecolor="white", linewidth=0.7, zorder=4)
    rotular(ax, ex.ordem_por_grau(g)[:6], coords)
    ax.text(-74, -33.5, f"{g.n_vertices()} aeroportos · {g.n_arestas()} rotas"
            "\ntamanho do ponto = grau", fontsize=10, color="#555555")
    caminho = os.path.join(pasta, "09_mapa_malha.png")
    fig.savefig(caminho)
    plt.close(fig)
    return caminho


def mapa_sem_hubs(g, coords, estados, pasta, k=3):
    hubs = ex.ordem_por_grau(g)[:k]
    h = g.sem_vertices(hubs)
    comps = h.componentes_conexos()          # DFS
    fig, ax = base(estados)
    desenhar_arestas(ax, h, coords, alpha=0.3)
    maior = set(comps[0])
    # maior componente em cinza azulado; os aeroportos que se desligaram em cor
    ax.scatter([coords[v][0] for v in maior if v in coords],
               [coords[v][1] for v in maior if v in coords],
               s=14, color="#9db7d3", edgecolor="white", linewidth=0.5,
               zorder=3, label=f"maior componente ({len(maior)} aeroportos)")
    soltos = [v for c in comps[1:] for v in c if v in coords]
    ax.scatter([coords[v][0] for v in soltos], [coords[v][1] for v in soltos],
               s=38, color="#ec4647", edgecolor="white", linewidth=0.8,
               zorder=5, label=f"desconectados ({len(soltos)} aeroportos, "
                               f"{len(comps) - 1} componentes)")
    ax.scatter([coords[v][0] for v in hubs if v in coords],
               [coords[v][1] for v in hubs if v in coords],
               s=160, marker="X", color=TINTA, zorder=6, label="hubs removidos")
    rotular(ax, hubs, coords)
    ax.legend(loc="lower left", frameon=False, fontsize=10)
    caminho = os.path.join(pasta, "10_mapa_sem_hubs.png")
    fig.savefig(caminho)
    plt.close(fig)
    return caminho, len(comps)


def mapa_norte(g, coords, estados, pasta, k=5):
    """Rotas mínimas (BFS) de cada capital do Norte até Brasília/SP...
    mostrando antes e depois da remoção dos k maiores hubs."""
    hubs = ex.ordem_por_grau(g)[:k]
    norte = [c for c, (uf, _, _) in CAPITAIS.items() if uf in NORTE_UF]
    fig, axs = plt.subplots(1, 2, figsize=(14, 7))
    for ax, grafo, tit in [(axs[0], g, "malha completa"),
                           (axs[1], g.sem_vertices(hubs),
                            f"sem os {k} maiores hubs")]:
        plt.sca(ax)
        for _, aneis in estados:
            for anel in aneis:
                ax.add_patch(Polygon(anel, closed=True, facecolor=TERRA,
                                     edgecolor=BORDA, lw=0.6, zorder=0))
        ax.set_xlim(-74.5, -33.5)
        ax.set_ylim(-34.5, 6)
        ax.set_aspect(1 / math.cos(math.radians(14)))
        ax.axis("off")
        ax.set_title(tit, fontsize=13, loc="left")
        desenhar_arestas(ax, grafo, coords, alpha=0.18, lw=0.5)
        # quantas capitais cada capital do Norte alcança com 1 voo (BFS)
        for c in norte:
            ap = [a for a in CAPITAIS[c][2] if a in grafo.adj]
            if not ap or ap[0] not in coords:
                continue
            dist = grafo.bfs(ap)
            for outra, (uf, _, aps) in CAPITAIS.items():
                for a in aps:
                    if dist.get(a) == 1 and a in coords:
                        ax.plot(*zip(*arco(coords[ap[0]], coords[a])),
                                color=AZUL, lw=1.4, alpha=0.8, zorder=3)
        xs = [coords[CAPITAIS[c][2][0]] for c in norte
              if CAPITAIS[c][2][0] in coords]
        ax.scatter([p[0] for p in xs], [p[1] for p in xs], s=60,
                   color="#f2a600", edgecolor=TINTA, lw=0.8, zorder=5)
        if grafo is not g:
            ax.scatter([coords[v][0] for v in hubs if v in coords],
                       [coords[v][1] for v in hubs if v in coords],
                       s=130, marker="X", color=TINTA, zorder=6)
    axs[0].text(-74, -33.5, "linhas azuis: voos diretos das capitais do Norte "
                "(amarelo) para outras capitais", fontsize=10, color="#555555")
    caminho = os.path.join(pasta, "11_mapa_norte_sem_hubs.png")
    fig.savefig(caminho)
    plt.close(fig)
    return caminho


def main():
    p = argparse.ArgumentParser()
    p.add_argument("arquivos", nargs="+")
    p.add_argument("--estados", required=True)
    p.add_argument("--aeroportos", required=True)
    p.add_argument("--min-voos", type=int, default=4)
    p.add_argument("--saida", default="resultados")
    a = p.parse_args()
    os.makedirs(a.saida, exist_ok=True)
    pares, _ = ler_voos(a.arquivos)
    g, _ = construir_grafo(pares, min_voos=a.min_voos)
    coords = ler_coordenadas(a.aeroportos)
    faltam = sorted(v for v in g.adj if v not in coords)
    if faltam:
        print("Sem coordenadas (não aparecem no mapa):", ", ".join(faltam))
    estados = ler_estados(a.estados)
    print(mapa_completo(g, coords, estados, a.saida))
    print(mapa_sem_hubs(g, coords, estados, a.saida))
    print(mapa_norte(g, coords, estados, a.saida))


if __name__ == "__main__":
    main()
