"""Dados de referência: capitais (com seus aeroportos) e nomes de aeroportos."""

# Capital -> (UF, região, aeroportos com voos comerciais regulares).
# Cidades com mais de um aeroporto são tratadas como um único ponto (BFS
# multi-fonte). Ajuste aqui se quiser outra convenção (ex.: só GRU para SP).
CAPITAIS = {
    # Norte
    "Belém":          ("PA", "Norte", ["SBBE"]),
    "Manaus":         ("AM", "Norte", ["SBEG"]),
    "Porto Velho":    ("RO", "Norte", ["SBPV"]),
    "Rio Branco":     ("AC", "Norte", ["SBRB"]),
    "Boa Vista":      ("RR", "Norte", ["SBBV"]),
    "Macapá":         ("AP", "Norte", ["SBMQ"]),
    "Palmas":         ("TO", "Norte", ["SBPJ"]),
    # Nordeste
    "Salvador":       ("BA", "Nordeste", ["SBSV"]),
    "Recife":         ("PE", "Nordeste", ["SBRF"]),
    "Fortaleza":      ("CE", "Nordeste", ["SBFZ"]),
    "São Luís":       ("MA", "Nordeste", ["SBSL"]),
    "Teresina":       ("PI", "Nordeste", ["SBTE"]),
    "Natal":          ("RN", "Nordeste", ["SBSG"]),
    "João Pessoa":    ("PB", "Nordeste", ["SBJP"]),
    "Maceió":         ("AL", "Nordeste", ["SBMO"]),
    "Aracaju":        ("SE", "Nordeste", ["SBAR"]),
    # Centro-Oeste
    "Brasília":       ("DF", "Centro-Oeste", ["SBBR"]),
    "Goiânia":        ("GO", "Centro-Oeste", ["SBGO"]),
    "Cuiabá":         ("MT", "Centro-Oeste", ["SBCY"]),
    "Campo Grande":   ("MS", "Centro-Oeste", ["SBCG"]),
    # Sudeste
    "São Paulo":      ("SP", "Sudeste", ["SBGR", "SBSP"]),
    "Rio de Janeiro": ("RJ", "Sudeste", ["SBGL", "SBRJ"]),
    "Belo Horizonte": ("MG", "Sudeste", ["SBCF", "SBBH"]),
    "Vitória":        ("ES", "Sudeste", ["SBVT"]),
    # Sul
    "Curitiba":       ("PR", "Sul", ["SBCT"]),
    "Florianópolis":  ("SC", "Sul", ["SBFL"]),
    "Porto Alegre":   ("RS", "Sul", ["SBPA"]),
}

REGIOES = ["Norte", "Nordeste", "Centro-Oeste", "Sudeste", "Sul"]

# Nomes curtos para rótulos de gráficos (o que faltar aparece como código ICAO).
NOMES = {
    "SBKP": "Viracopos", "SBGR": "Guarulhos", "SBSP": "Congonhas",
    "SBBR": "Brasília", "SBCF": "Confins", "SBBH": "Pampulha",
    "SBGL": "Galeão", "SBRJ": "Santos Dumont", "SBRF": "Recife",
    "SBSV": "Salvador", "SBFZ": "Fortaleza", "SBPA": "Porto Alegre",
    "SBCT": "Curitiba", "SBFL": "Florianópolis", "SBBE": "Belém",
    "SBEG": "Manaus", "SBGO": "Goiânia", "SBCY": "Cuiabá",
    "SBCG": "Campo Grande", "SBVT": "Vitória", "SBSL": "São Luís",
    "SBTE": "Teresina", "SBSG": "Natal", "SBJP": "João Pessoa",
    "SBMO": "Maceió", "SBAR": "Aracaju", "SBPJ": "Palmas",
    "SBPV": "Porto Velho", "SBRB": "Rio Branco", "SBBV": "Boa Vista",
    "SBMQ": "Macapá", "SBFI": "Foz do Iguaçu", "SBNF": "Navegantes",
    "SBUL": "Uberlândia", "SBRP": "Ribeirão Preto", "SBLO": "Londrina",
    "SBMG": "Maringá", "SBJV": "Joinville", "SBSR": "S. J. do Rio Preto",
    "SBPS": "Porto Seguro", "SBIL": "Ilhéus", "SBSN": "Santarém",
    "SBMA": "Marabá", "SBIZ": "Imperatriz", "SBTT": "Tabatinga",
    "SBTF": "Tefé", "SBCZ": "Cruzeiro do Sul", "SBJU": "Juazeiro do Norte",
    "SBPL": "Petrolina", "SBKG": "Campina Grande", "SBCH": "Chapecó",
    "SBCX": "Caxias do Sul", "SBSI": "Sinop", "SBAT": "Alta Floresta",
    "SBMK": "Montes Claros", "SBCA": "Cascavel", "SBPF": "Passo Fundo",
    "SBAQ": "Araraquara", "SBCR": "Corumbá", "SBDO": "Dourados",
    "SBJA": "Jaguaruna", "SBML": "Marília", "SBPP": "Ponta Porã",
    "SBRD": "Rondonópolis", "SBSO": "Sorriso", "SDSC": "São Carlos",
    "SBAX": "Araxá", "SBGV": "Gov. Valadares", "SBIP": "Ipatinga",
    "SBJE": "Jericoacoara", "SBUR": "Uberaba", "SBVG": "Varginha",
    "SNDT": "Diamantina", "SNDV": "Divinópolis", "SNJR": "São João del-Rei",
    "SNPD": "Patos de Minas", "SNTO": "Teófilo Otoni", "SNZR": "Paracatu",
    "SIMK": "Franca", "SNJM": "Manhuaçu", "SNLN": "Linhares", "SNSS": "Salinas", "SBOI": "Oiapoque", "SBCZ": "Cruzeiro do Sul",
}

# Prefixos ICAO de aeródromos brasileiros.
PREFIXOS_BR = ("SB", "SD", "SI", "SJ", "SN", "SS", "SW")


def nome(icao):
    return NOMES.get(icao, icao)


def eh_brasileiro(icao):
    return isinstance(icao, str) and icao.upper().startswith(PREFIXOS_BR)
