# analyzer.py
# Calcula les metriques de la connexio a partir de la sessio llegida:
# latencia mitjana, minima i maxima, jitter i percentatge de paquets perduts.


def mitjana(llista):
    # Sumem tots els valors i dividim pel nombre de valors
    suma = 0
    for valor in llista:
        suma += valor
    return suma / len(llista)


def minim(llista):
    # Comencem suposant que el primer es el mes petit
    # i el canviem cada vegada que en trobem un de mes petit
    petit = llista[0]
    for valor in llista:
        if valor < petit:
            petit = valor
    return petit


def maxim(llista):
    # Igual que minim() pero buscant el mes gran
    gran = llista[0]
    for valor in llista:
        if valor > gran:
            gran = valor
    return gran


def calcular_jitter(latencies):
    # El jitter mesura com de "irregular" es la connexio.
    # Mirem la diferencia entre cada latencia i l'anterior
    # i despres fem la mitjana de totes aquestes diferencies.
    # Exemple: [10, 20, 15] -> diferencies 10 i 5 -> jitter = 7.5
    if len(latencies) < 2:
        return 0  # amb un sol paquet no hi ha res a comparar
    diferencies = []
    for i in range(1, len(latencies)):
        diferencia = latencies[i] - latencies[i - 1]
        if diferencia < 0:
            diferencia = -diferencia  # ens quedem amb el valor positiu
        diferencies.append(diferencia)
    return mitjana(diferencies)


def analitzar(sessio):
    # Rep el diccionari de la sessio (el crea io_handler.py)
    # i retorna un diccionari amb totes les metriques
    latencies = sessio["latencies"]  # nomes els paquets que han arribat
    enviats = sessio["enviats"]
    perduts = sessio["perduts"]

    # Percentatge de perdua = perduts / enviats * 100
    if enviats > 0:
        percentatge_perdua = perduts / enviats * 100
    else:
        percentatge_perdua = 0

    # Si s'han perdut tots els paquets no tenim cap latencia,
    # i si fessim la mitjana dividiriem per zero. Posem 0 a tot.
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
