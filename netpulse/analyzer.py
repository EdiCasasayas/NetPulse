# Calcul de la latencia, el jitter i la perdua de paquets


def mitjana(llista):
    suma = 0
    for valor in llista:
        suma += valor
    return suma / len(llista)


def minim(llista):
    petit = llista[0]
    for valor in llista:
        if valor < petit:
            petit = valor
    return petit


def maxim(llista):
    gran = llista[0]
    for valor in llista:
        if valor > gran:
            gran = valor
    return gran


def calcular_jitter(latencies):
    # mitjana de les diferencies entre cada latencia i l'anterior
    if len(latencies) < 2:
        return 0
    diferencies = []
    for i in range(1, len(latencies)):
        diferencia = latencies[i] - latencies[i - 1]
        if diferencia < 0:
            diferencia = -diferencia
        diferencies.append(diferencia)
    return mitjana(diferencies)


def analitzar(sessio):
    latencies = sessio["latencies"]
    enviats = sessio["enviats"]
    perduts = sessio["perduts"]

    if enviats > 0:
        percentatge_perdua = perduts / enviats * 100
    else:
        percentatge_perdua = 0

    # si s'han perdut tots no podem calcular la latencia
    if len(latencies) == 0:
        return {"mitjana": 0, "minim": 0, "maxim": 0, "jitter": 0,
                "enviats": enviats, "perduts": perduts, "perdua": percentatge_perdua}

    metriques = {
        "mitjana": mitjana(latencies),
        "minim": minim(latencies),
        "maxim": maxim(latencies),
        "jitter": calcular_jitter(latencies),
        "enviats": enviats,
        "perduts": perduts,
        "perdua": percentatge_perdua,
    }
    return metriques
