"""Gera um CSV FALSO no formato do VRA, só para testar o pipeline de ponta a
ponta. Os resultados obtidos com ele NÃO dizem nada sobre a malha real.

    python tests/gerar_sintetico.py /tmp/VRA_sintetico.csv
"""
import random
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from referencia import CAPITAIS

rng = random.Random(1)
hubs = ["SBGR", "SBBR", "SBKP", "SBCF", "SBRF"]
capitais = sorted({a for _, _, aps in CAPITAIS.values() for a in aps})
regionais = [f"SW{i:02d}" for i in range(60)]
rotas = set()
for h in hubs:
    for c in capitais:
        if c != h and rng.random() < 0.7:
            rotas.add((h, c))
for c in capitais:
    for d in capitais:
        if c < d and rng.random() < 0.06:
            rotas.add((c, d))
for r in regionais:
    for alvo in rng.sample(capitais + hubs, rng.choice([1, 1, 2])):
        rotas.add((r, alvo))
with open(sys.argv[1], "w", encoding="latin-1") as f:
    f.write("Atualizado em: sintético\n")
    f.write("ICAO Empresa Aérea;Número Voo;Código Tipo Linha;ICAO Aeródromo Origem;"
            "ICAO Aeródromo Destino;Situação Voo\n")
    n = 0
    for o, d in rotas:
        for _ in range(rng.randint(4, 30)):
            for a, b in ((o, d), (d, o)):
                n += 1
                f.write(f"XXX;{n};N;{a};{b};REALIZADO\n")
print("linhas:", n)
