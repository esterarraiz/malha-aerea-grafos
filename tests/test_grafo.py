"""Confere DFS/BFS próprias contra a networkx e o leitor de CSV.

Rodar a partir da pasta do projeto:  python -m pytest tests -q
"""
import math
import os
import random
import sys
import tempfile

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import networkx as nx  # usada só para conferência

import experimentos as ex
from dados import construir_grafo, ler_voos
from grafo import Grafo


def _aleatorio(n, p, semente):
    rng = random.Random(semente)
    g, h = Grafo(), nx.Graph()
    for v in range(n):
        g.adicionar_vertice(str(v))
        h.add_node(str(v))
    for u in range(n):
        for v in range(u + 1, n):
            if rng.random() < p:
                g.adicionar_aresta(str(u), str(v))
                h.add_edge(str(u), str(v))
    return g, h


def test_componentes_e_bfs_batem_com_networkx():
    for semente in range(30):
        g, h = _aleatorio(60, 0.03, semente)
        meus = sorted(sorted(c) for c in g.componentes_conexos())
        deles = sorted(sorted(c) for c in nx.connected_components(h))
        assert meus == deles
        for s in ["0", "7", "33"]:
            assert g.bfs(s) == nx.single_source_shortest_path_length(h, s)


def test_bfs_multifonte():
    g = Grafo()
    for u, v in [("A", "B"), ("B", "C"), ("C", "D"), ("X", "D")]:
        g.adicionar_aresta(u, v)
    assert g.bfs(["A", "X"]) == {"A": 0, "X": 0, "B": 1, "D": 1, "C": 2}


def test_remocao_e_resiliencia():
    # estrela com centro H e uma ponte H-I: remover H fragmenta tudo
    g = Grafo()
    for f in "abcde":
        g.adicionar_aresta("H", f)
    g.adicionar_aresta("H", "I")
    g.adicionar_aresta("I", "z")
    r = ex.resiliencia_dirigida(g, 2)
    # k=1 tira H: {a},{b},{c},{d},{e},{I,z}; k=2 tira I: sobra z isolado
    assert list(r["componentes"]) == [1, 6, 6]
    assert r.loc[2, "removido"] == "I"
    assert r.loc[1, "removido"] == "H"
    assert g.n_vertices() == 8  # original intacto


def test_leitor_vra_e_grafo():
    csv = ("Atualizado em: 2026-11-05\n"
           "ICAO Empresa Aérea;Número Voo;Código Tipo Linha;ICAO Aeródromo Origem;"
           "ICAO Aeródromo Destino;Situação Voo\n")
    linhas = (
        [("N", "SBGR", "SBBR", "REALIZADO")] * 5 +
        [("N", "SBBR", "SBGR", "REALIZADO")] * 5 +
        [("N", "SBBR", "SBPJ", "REALIZADO")] * 2 +
        [("N", "SBPJ", "SBBR", "REALIZADO")] * 2 +
        [("N", "SBGR", "SBPJ", "REALIZADO")] * 1 +       # abaixo do limiar
        [("N", "SBGR", "SBEG", "CANCELADO")] * 9 +       # cancelado
        [("I", "SBGR", "KMIA", "REALIZADO")] * 9         # internacional
    )
    for i, (t, o, d, s) in enumerate(linhas):
        csv += f"TAM;{i};{t};{o};{d};{s}\n"
    with tempfile.NamedTemporaryFile("wb", suffix=".csv", delete=False) as f:
        f.write(csv.encode("latin-1"))
    pares, info = ler_voos(f.name)
    os.unlink(f.name)
    g, _ = construir_grafo(pares, min_voos=4)
    assert sorted(g.vertices()) == ["SBBR", "SBGR", "SBPJ"]
    assert g.n_arestas() == 2
    assert info["voos_internacionais_descartados"] == 9


def test_matriz_capitais():
    g = Grafo()
    g.adicionar_aresta("SBPJ", "SBBR")
    g.adicionar_aresta("SBBR", "SBSP")   # SP via Congonhas
    g.adicionar_aresta("SBBE", "SBMQ")   # componente separado
    mat = ex.matriz_capitais(g)
    assert mat.loc["Palmas", "São Paulo"] == 2
    assert mat.loc["Palmas", "Belém"] == math.inf
    assert math.isnan(mat.loc["Palmas", "Manaus"])  # sem aeroporto no grafo


def test_leitor_dados_estatisticos():
    csv = ("EMPRESA_SIGLA;ANO;MES;AEROPORTO_DE_ORIGEM_SIGLA;AEROPORTO_DE_ORIGEM_NOME;"
           "AEROPORTO_DE_DESTINO_SIGLA;AEROPORTO_DE_DESTINO_NOME;NATUREZA;GRUPO_DE_VOO;DECOLAGENS\n"
           "GLO;2026;10;SBGR;GUARULHOS;SBPJ;PALMAS;DOMÉSTICA;REGULAR;30\n"
           "GLO;2026;9;SBGR;GUARULHOS;SBEG;MANAUS;DOMÉSTICA;REGULAR;30\n"
           "GLO;2026;10;SBGR;GUARULHOS;SBRB;RIO BRANCO;DOMÉSTICA;NÃO REGULAR;30\n"
           "GLO;2026;10;SBGR;GUARULHOS;SBBR;BRASILIA;DOMÉSTICA;REGULAR;2\n")
    with tempfile.NamedTemporaryFile("wb", suffix=".csv", delete=False) as f:
        f.write(csv.encode("utf-8-sig"))
    pares, _ = ler_voos(f.name, ano=2026, meses=[10])
    os.unlink(f.name)
    g, _ = construir_grafo(pares, min_voos=4)
    assert sorted(g.vertices()) == ["SBGR", "SBPJ"]
