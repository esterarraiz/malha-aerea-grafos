"""Leitura dos dados da ANAC e construção do grafo da malha aérea.

Fonte principal: VRA - Voo Regular Ativo (ANAC, dados abertos), um CSV por
mês com uma linha por voo. O formato muda um pouco entre anos (nomes de
colunas, encoding, linha "Atualizado em" no topo), então a leitura procura as
colunas pelo significado e não pelo nome exato.

Também aceita uma lista de arestas simples (CSV com colunas origem,destino e,
opcionalmente, voos), útil para testes ou para outra fonte de dados.
"""
import io
import unicodedata
from collections import Counter

import pandas as pd

from grafo import Grafo
from referencia import NOMES, eh_brasileiro


def _normalizar(txt):
    txt = unicodedata.normalize("NFKD", str(txt))
    txt = "".join(c for c in txt if not unicodedata.combining(c))
    return txt.lower().strip()


def _ler_texto(caminho):
    bruto = open(caminho, "rb").read()
    for enc in ("utf-8-sig", "latin-1"):
        try:
            return bruto.decode(enc)
        except UnicodeDecodeError:
            continue
    raise ValueError(f"Não consegui decodificar {caminho}")


def _ler_csv(caminho):
    """Lê o CSV pulando linhas de cabeçalho extras (ex.: 'Atualizado em')."""
    texto = _ler_texto(caminho)
    linhas = texto.splitlines()
    inicio = 0
    for i, linha in enumerate(linhas[:20]):
        n = _normalizar(linha)
        if "origem" in n and "destino" in n:
            inicio = i
            break
    cab = linhas[inicio]
    sep = max([";", ",", "\t", "|"], key=cab.count)
    return pd.read_csv(io.StringIO("\n".join(linhas[inicio:])), sep=sep,
                       dtype=str, keep_default_na=False)


def _achar_coluna(df, *obrigatorias, opcional=False, preferir=()):
    candidatas = []
    for col in df.columns:
        n = _normalizar(col)
        if all(p in n for p in obrigatorias):
            candidatas.append(col)
    for pref in preferir:  # ex.: preferir a coluna com "icao" à de nome
        for col in candidatas:
            if pref in _normalizar(col):
                return col
    if candidatas:
        return candidatas[0]
    if opcional:
        return None
    raise KeyError(f"Coluna com {obrigatorias} não encontrada. "
                   f"Colunas do arquivo: {list(df.columns)}")


def ler_voos(caminhos, tipos_linha=None, situacao="REALIZADO", ano=None,
             meses=None, grupo="REGULAR"):
    """Lê um ou mais CSVs (VRA ou lista de arestas) e devolve um DataFrame
    com colunas origem, destino, voos (uma linha por par dirigido) e um
    dicionário com informações sobre a filtragem.

    Formatos aceitos:
    - VRA (uma linha por voo; filtra 'Situação Voo' == REALIZADO);
    - Dados Estatísticos da ANAC (uma linha por etapa/mês, com DECOLAGENS;
      filtra GRUPO_DE_VOO == REGULAR e, se dados, ANO e MES);
    - lista de arestas (origem, destino[, voos]).
    """
    if isinstance(caminhos, str):
        caminhos = [caminhos]
    partes, info = [], Counter()
    for caminho in caminhos:
        df = _ler_csv(caminho)
        info["linhas_lidas"] += len(df)
        col_o = _achar_coluna(df, "origem", preferir=("icao", "sigla"))
        col_d = _achar_coluna(df, "destino", preferir=("icao", "sigla"))
        col_sit = _achar_coluna(df, "situacao", opcional=True)
        col_tipo = _achar_coluna(df, "tipo", "linha", opcional=True)
        col_voos = (_achar_coluna(df, "decolagens", opcional=True)
                    or _achar_coluna(df, "voos", opcional=True))
        col_grupo = _achar_coluna(df, "grupo", opcional=True)
        col_ano = next((c for c in df.columns if _normalizar(c) == "ano"), None)
        col_mes = next((c for c in df.columns if _normalizar(c) == "mes"), None)

        if col_ano and ano:
            df = df[pd.to_numeric(df[col_ano], errors="coerce") == ano]
        if col_mes and meses:
            df = df[pd.to_numeric(df[col_mes], errors="coerce").isin(meses)]
        if col_grupo and grupo:
            df = df[df[col_grupo].str.upper().str.strip() == grupo]
            info["apos_filtro_grupo"] += len(df)

        if col_sit and situacao:
            df = df[df[col_sit].str.upper().str.strip() == situacao]
            info["apos_filtro_situacao"] += len(df)
        if col_tipo is not None:
            info.update({f"tipo_linha={t}": n for t, n in
                         df[col_tipo].str.strip().value_counts().items()})
            if tipos_linha:
                df = df[df[col_tipo].str.strip().isin(tipos_linha)]

        # Se o arquivo traz nomes de aeroportos, usa nos rótulos.
        for lado in ("origem", "destino"):
            col_nome = _achar_coluna(df, lado, "nome", opcional=True)
            col_cod = col_o if lado == "origem" else col_d
            if col_nome and col_nome != col_cod:
                for cod, nm in zip(df[col_cod], df[col_nome]):
                    cod = cod.strip().upper()
                    if cod and nm and cod not in NOMES:
                        NOMES[cod] = nm.strip().title()[:22]

        voos = (pd.to_numeric(df[col_voos], errors="coerce").fillna(0)
                if col_voos else pd.Series(1, index=df.index))
        partes.append(pd.DataFrame({
            "origem": df[col_o].str.strip().str.upper(),
            "destino": df[col_d].str.strip().str.upper(),
            "voos": voos.values,
        }))

    voos = pd.concat(partes, ignore_index=True)
    domestico = voos["origem"].map(eh_brasileiro) & voos["destino"].map(eh_brasileiro)
    info["voos_domesticos"] = int(voos.loc[domestico, "voos"].sum())
    info["voos_internacionais_descartados"] = int(voos.loc[~domestico, "voos"].sum())
    voos = voos[domestico & (voos["origem"] != voos["destino"])]
    pares = voos.groupby(["origem", "destino"], as_index=False)["voos"].sum()
    return pares, dict(info)


def construir_grafo(pares, min_voos=1):
    """Grafo não dirigido: aresta {u, v} se houve pelo menos `min_voos` voos
    entre u e v no período (somando os dois sentidos). O limiar descarta
    ligações esporádicas (desvios, voos extras) que não são rotas regulares."""
    contagem = Counter()
    for o, d, n in pares[["origem", "destino", "voos"]].itertuples(index=False):
        contagem[tuple(sorted((o, d)))] += n
    g = Grafo()
    for (u, v), n in contagem.items():
        if n >= min_voos:
            g.adicionar_aresta(u, v)
    # Pares dirigidos que sobrevivem ao filtro (comparável às "726 conexões"
    # do grafo dirigido de Couto et al.)
    mantidos = {k for k, n in contagem.items() if n >= min_voos}
    arcos = int(sum(1 for o, d in zip(pares["origem"], pares["destino"])
                    if tuple(sorted((o, d))) in mantidos))
    return g, {"arcos_dirigidos": arcos, "pares_descartados_limiar":
               len(contagem) - len(mantidos)}
