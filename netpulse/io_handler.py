# Lectura dels fitxers de dades (CSV o JSON)

import json


def convertir_valor(text):
    # retorna la latencia, -1 si el paquet s'ha perdut o None si el valor no val
    text = text.strip()
    if text == "" or text == "-1":
        return -1
    try:
        valor = float(text)
    except ValueError:
        return None
    if valor < 0:
        return None
    return valor


def llegir_csv(nom_fitxer):
    fitxer = open(nom_fitxer, "r", encoding="utf-8")
    linies = fitxer.readlines()
    fitxer.close()

    if len(linies) == 0:
        print("Error: el fitxer CSV és buit")
        return None

    # busquem la columna de la latencia a la primera linia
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
    for linia in linies[1:]:
        num_linia += 1
        if linia.strip() == "":
            continue
        parts = linia.strip().split(",")
        valor = convertir_valor(parts[columna])
        if valor is None:
            print(f"Error: valor incorrecte a la línia {num_linia}: '{parts[columna].strip()}'")
            return None
        valors.append(valor)
    return valors


def llegir_json(nom_fitxer):
    fitxer = open(nom_fitxer, "r", encoding="utf-8")
    try:
        dades = json.load(fitxer)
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
        if mostra is None:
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
    # retorna un diccionari amb la sessio, o None si hi ha algun error
    if nom_fitxer[-4:] == ".csv":
        tipus = "csv"
    elif nom_fitxer[-5:] == ".json":
        tipus = "json"
    else:
        print("Error: format no suportat, fes servir .csv o .json")
        return None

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

    if connexio is None:
        connexio = connexio_fitxer
    if connexio is None:
        connexio = "desconegut"

    sessio = {
        "fitxer": nom_fitxer,
        "connexio": connexio,
        "latencies": latencies,
        "enviats": len(valors),
        "perduts": perduts,
    }
    return sessio
