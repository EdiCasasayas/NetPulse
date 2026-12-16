# io_handler.py
# Llegeix el fitxer de dades (CSV o JSON), comprova que estigui be
# i crea la "sessio": un diccionari amb les latencies i els paquets perduts.

import json  # per llegir fitxers JSON


def convertir_valor(text):
    # Converteix un valor del fitxer a numero. Retorna:
    #   - la latencia (float) si el valor es correcte
    #   - -1 si el paquet s'ha perdut ("-1" o cel·la buida)
    #   - None si el valor no es valid (text, numero negatiu...)
    text = text.strip()  # treu espais i salts de linia
    if text == "" or text == "-1":
        return -1
    try:
        valor = float(text)
    except ValueError:
        return None  # no es un numero, per exemple "abc"
    if valor < 0:
        return None
    return valor


def llegir_csv(nom_fitxer):
    # Llegeix el CSV i retorna la llista de valors (o None si hi ha error)
    fitxer = open(nom_fitxer, "r", encoding="utf-8")
    linies = fitxer.readlines()  # llista amb totes les linies del fitxer
    fitxer.close()

    if len(linies) == 0:
        print("Error: el fitxer CSV és buit")
        return None

    # La primera linia es la capcalera (noms de les columnes).
    # Busquem en quina columna hi ha la latencia.
    capcalera = linies[0].strip().lower().split(",")
    if "latency_ms" in capcalera:
        columna = capcalera.index("latency_ms")
    elif len(capcalera) == 1:
        columna = 0  # format de L2, una sola columna
    else:
        print("Error: falta la columna 'latency_ms'")
        return None

    valors = []
    num_linia = 1
    for linia in linies[1:]:  # saltem la capcalera
        num_linia += 1  # per poder dir a quina linia hi ha l'error
        if linia.strip() == "":
            continue
        parts = linia.strip().split(",")  # separem les columnes per comes
        valor = convertir_valor(parts[columna])
        if valor is None:
            print(f"Error: valor incorrecte a la línia {num_linia}: '{parts[columna].strip()}'")
            return None
        valors.append(valor)
    return valors


def llegir_json(nom_fitxer):
    # El JSON ha de ser aixi: {"connection_type": "Wi-Fi", "samples": [12.1, null, ...]}
    # Retorna dues coses: la llista de valors i el tipus de connexio
    fitxer = open(nom_fitxer, "r", encoding="utf-8")
    try:
        dades = json.load(fitxer)  # converteix el JSON en un diccionari
    except ValueError:
        fitxer.close()
        print("Error: el JSON no té un format correcte")
        return None, None
    fitxer.close()

    if "samples" not in dades:
        print("Error: el JSON ha de tenir una llista 'samples'")
        return None, None

    valors = []
    for i, mostra in enumerate(dades["samples"]):
        if mostra is None:  # null al JSON = paquet perdut
            valors.append(-1)
        else:
            valor = convertir_valor(str(mostra))
            if valor is None:
                print(f"Error: valor incorrecte a la mostra {i + 1}: '{mostra}'")
                return None, None
            valors.append(valor)

    connexio = None
    if "connection_type" in dades:
        connexio = dades["connection_type"]
    return valors, connexio


def llegir_fitxer(nom_fitxer, connexio=None):
    # Funcio principal del modul: la crida cli.py.
    # Retorna un diccionari amb la sessio, o None si hi ha algun error.

    # Mirem l'extensio amb slicing (els ultims caracters del nom)
    if nom_fitxer[-4:] == ".csv":
        tipus = "csv"
    elif nom_fitxer[-5:] == ".json":
        tipus = "json"
    else:
        print("Error: format no suportat, fes servir .csv o .json")
        return None

    # Si el fitxer no existeix, open() dona FileNotFoundError i el capturem
    try:
        if tipus == "csv":
            valors = llegir_csv(nom_fitxer)
            connexio_fitxer = None
        else:
            valors, connexio_fitxer = llegir_json(nom_fitxer)
    except FileNotFoundError:
        print(f"Error: no s'ha trobat el fitxer {nom_fitxer}")
        return None

    if valors is None:
        return None
    if len(valors) == 0:
        print("Error: el fitxer no té cap paquet")
        return None

    # separem els paquets rebuts dels perduts, com a L2
    latencies = []
    perduts = 0
    for valor in valors:
        if valor == -1:
            perduts += 1
        else:
            latencies.append(valor)

    # Tipus de connexio: el que tria l'usuari, si no el del fitxer, si no "desconegut"
    if connexio is None:
        connexio = connexio_fitxer
    if connexio is None:
        connexio = "desconegut"

    # Aquest diccionari es el que es passa a analyzer.py
    sessio = {
        "fitxer": nom_fitxer,
        "connexio": connexio,
        "latencies": latencies,
        "enviats": len(valors),
        "perduts": perduts,
    }
    return sessio
