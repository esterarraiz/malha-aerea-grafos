"""Grafo não dirigido simples com DFS e BFS implementadas do zero.

A malha aérea é modelada como G = (V, E): cada aeroporto é um vértice e há
uma aresta {u, v} quando existe voo direto entre u e v (em qualquer sentido).
Representação: lista de adjacência (dict vértice -> set de vizinhos), o que dá
DFS e BFS em O(|V| + |E|).
"""
from collections import deque


class Grafo:
    def __init__(self):
        self.adj = {}

    # ------------------------------------------------------------------ básico
    def adicionar_vertice(self, v):
        self.adj.setdefault(v, set())

    def adicionar_aresta(self, u, v):
        if u == v:  # laços não fazem sentido numa malha aérea
            return
        self.adicionar_vertice(u)
        self.adicionar_vertice(v)
        self.adj[u].add(v)
        self.adj[v].add(u)

    def vertices(self):
        return list(self.adj)

    def n_vertices(self):
        return len(self.adj)

    def n_arestas(self):
        return sum(len(viz) for viz in self.adj.values()) // 2

    def grau(self, v):
        return len(self.adj[v])

    def graus(self):
        return {v: len(viz) for v, viz in self.adj.items()}

    def copia(self):
        g = Grafo()
        g.adj = {v: set(viz) for v, viz in self.adj.items()}
        return g

    def remover_vertice(self, v):
        for w in self.adj.pop(v, ()):
            self.adj[w].discard(v)

    def sem_vertices(self, removidos):
        """Retorna uma cópia do grafo sem os vértices de `removidos`."""
        removidos = set(removidos)
        g = Grafo()
        g.adj = {v: {w for w in viz if w not in removidos}
                 for v, viz in self.adj.items() if v not in removidos}
        return g

    # --------------------------------------------------------------- DFS
    def componentes_conexos(self):
        """Componentes conexos via busca em profundidade (DFS).

        DFS iterativa (pilha explícita) para não estourar o limite de
        recursão do Python. Cada vértice entra na pilha como "descoberto"
        uma única vez e cada aresta é examinada duas vezes: O(|V| + |E|).
        Retorna a lista de componentes (listas de vértices), da maior para a
        menor.
        """
        visitado = set()
        componentes = []
        for s in self.adj:
            if s in visitado:
                continue
            comp = []
            pilha = [s]
            visitado.add(s)
            while pilha:
                u = pilha.pop()
                comp.append(u)
                for w in self.adj[u]:
                    if w not in visitado:
                        visitado.add(w)
                        pilha.append(w)
            componentes.append(comp)
        componentes.sort(key=len, reverse=True)
        return componentes

    # --------------------------------------------------------------- BFS
    def bfs(self, fontes):
        """Distâncias mínimas (em número de arestas = voos) a partir de um
        conjunto de fontes, via busca em largura (BFS) multi-fonte.

        Usar várias fontes permite tratar uma cidade com mais de um
        aeroporto (ex.: São Paulo = GRU + CGH) como um único ponto de
        partida: a distância à cidade é a do aeroporto mais próximo.
        Vértices inalcançáveis não aparecem no dicionário retornado.
        """
        if isinstance(fontes, str):
            fontes = [fontes]
        dist = {}
        fila = deque()
        for s in fontes:
            if s in self.adj and s not in dist:
                dist[s] = 0
                fila.append(s)
        while fila:
            u = fila.popleft()
            for w in self.adj[u]:
                if w not in dist:
                    dist[w] = dist[u] + 1
                    fila.append(w)
        return dist
