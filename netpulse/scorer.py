# scorer.py
# Dona una puntuacio de 0 a 100 a la connexio per a cada perfil d'us
# (videojocs, videotrucades i streaming) i la classifica en una categoria.

# Per a cada perfil i cada metrica guardem una tupla (valor bo, valor dolent):
#   - si la metrica es igual o millor que el valor bo  -> 100 punts
#   - si es igual o pitjor que el valor dolent         -> 0 punts
#   - si esta entre els dos, una nota proporcional
# Els "pesos" diuen quant compta cada metrica (latencia, jitter, perdua)
# i sumen 1. Per exemple, als videojocs la latencia compta la meitat (0.5).
PERFILS = {
    "videojocs": {
        "latencia": (30, 150),   # ms
        "jitter": (5, 40),       # ms
        "perdua": (0.5, 5),      # %
        "pesos": (0.5, 0.3, 0.2),
    },
    "videotrucades": {
        "latencia": (80, 300),
        "jitter": (10, 50),
        "perdua": (1, 8),
        "pesos": (0.3, 0.35, 0.35),
    },
    "streaming": {
        "latencia": (150, 600),
        "jitter": (30, 150),
        "perdua": (2, 10),
        "pesos": (0.15, 0.25, 0.6),  # el buffer amaga la latencia, la perdua es el que mes molesta
    },
}

# Nota maxima que pot tenir una connexio si alguna metrica es dolenta del tot
LIMIT_CRITICA = 39.9


def subpuntuacio(valor, limits):
    # Nota de 0 a 100 d'una sola metrica
    bo = limits[0]
    dolent = limits[1]
    if valor <= bo:
        return 100
    if valor >= dolent:
        return 0
    # Entre els dos fem una regla de tres (interpolacio lineal).
    # Exemple: bo=30, dolent=150, valor=90 -> just al mig -> 50 punts
    return 100 * (dolent - valor) / (dolent - bo)


def categoria(puntuacio):
    # Passa la nota numerica a una categoria (RF-04)
    if puntuacio >= 85:
        return "Excel·lent"
    elif puntuacio >= 65:
        return "Acceptable"
    elif puntuacio >= 40:
        return "Deficient"
    else:
        return "Crítica"


def puntuar_perfil(metriques, perfil):
    limits = PERFILS[perfil]

    # 1) Nota de cada metrica per separat
    if metriques["enviats"] == metriques["perduts"]:
        # no ha arribat cap paquet: tot a zero
        subs = {"latencia": 0, "jitter": 0, "perdua": 0}
    else:
        subs = {
            "latencia": subpuntuacio(metriques["mitjana"], limits["latencia"]),
            "jitter": subpuntuacio(metriques["jitter"], limits["jitter"]),
            "perdua": subpuntuacio(metriques["perdua"], limits["perdua"]),
        }

    # 2) Mitjana ponderada: cada nota per el seu pes
    pesos = limits["pesos"]
    puntuacio = subs["latencia"] * pesos[0] + subs["jitter"] * pesos[1] + subs["perdua"] * pesos[2]

    # 3) Capping: si alguna metrica ha tret un 0, la connexio no pot passar
    #    de Critica encara que les altres siguin perfectes
    if subs["latencia"] == 0 or subs["jitter"] == 0 or subs["perdua"] == 0:
        if puntuacio > LIMIT_CRITICA:
            puntuacio = LIMIT_CRITICA

    puntuacio = round(puntuacio, 1)
    # Retornem un diccionari amb tot el que necessitarem despres
    return {"perfil": perfil, "puntuacio": puntuacio,
            "categoria": categoria(puntuacio), "subs": subs}


def puntuar_tots(metriques):
    # Fa puntuar_perfil() per als tres perfils i retorna una llista
    resultats = []
    for perfil in PERFILS:
        resultats.append(puntuar_perfil(metriques, perfil))
    return resultats
