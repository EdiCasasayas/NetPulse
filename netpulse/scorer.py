# Puntuacio de 0 a 100 per a cada perfil i categoria

# per a cada metrica: (valor bo -> 100 punts, valor dolent -> 0 punts)
# i els pesos (latencia, jitter, perdua)
PERFILS = {
    "videojocs": {
        "latencia": (30, 150),
        "jitter": (5, 40),
        "perdua": (0.5, 5),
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
        "pesos": (0.15, 0.25, 0.6),
    },
}

LIMIT_CRITICA = 39.9


def subpuntuacio(valor, limits):
    bo = limits[0]
    dolent = limits[1]
    if valor <= bo:
        return 100
    if valor >= dolent:
        return 0
    # entre els dos fem una regla de tres (interpolacio lineal)
    return 100 * (dolent - valor) / (dolent - bo)


def categoria(puntuacio):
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

    if metriques["enviats"] == metriques["perduts"]:
        subs = {"latencia": 0, "jitter": 0, "perdua": 0}
    else:
        subs = {
            "latencia": subpuntuacio(metriques["mitjana"], limits["latencia"]),
            "jitter": subpuntuacio(metriques["jitter"], limits["jitter"]),
            "perdua": subpuntuacio(metriques["perdua"], limits["perdua"]),
        }

    pesos = limits["pesos"]
    puntuacio = subs["latencia"] * pesos[0] + subs["jitter"] * pesos[1] + subs["perdua"] * pesos[2]

    # si alguna metrica arriba al valor dolent, com a molt Critica
    if subs["latencia"] == 0 or subs["jitter"] == 0 or subs["perdua"] == 0:
        if puntuacio > LIMIT_CRITICA:
            puntuacio = LIMIT_CRITICA

    puntuacio = round(puntuacio, 1)
    return {"perfil": perfil, "puntuacio": puntuacio,
            "categoria": categoria(puntuacio), "subs": subs}


def puntuar_tots(metriques):
    resultats = []
    for perfil in PERFILS:
        resultats.append(puntuar_perfil(metriques, perfil))
    return resultats
