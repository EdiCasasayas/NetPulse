# Historial de les analisis a data/history.json

import json
from datetime import datetime

FITXER_HISTORIAL = "data/history.json"


def carregar_historial():
    try:
        fitxer = open(FITXER_HISTORIAL, "r", encoding="utf-8")
    except FileNotFoundError:
        return []  # encara no hi ha historial
    try:
        historial = json.load(fitxer)
    except ValueError:
        historial = []  # si el fitxer esta malament comencem de zero
    fitxer.close()
    return historial


def desar_analisi(sessio, metriques, resultats):
    historial = carregar_historial()

    puntuacions = {}
    for resultat in resultats:
        puntuacions[resultat["perfil"]] = resultat["puntuacio"]

    nom = sessio["fitxer"].split("/")[-1]
    historial.append({
        "data": datetime.now().strftime("%Y-%m-%d %H:%M"),
        "fitxer": nom,
        "connexio": sessio["connexio"],
        "latencia": round(metriques["mitjana"], 2),
        "jitter": round(metriques["jitter"], 2),
        "perdua": round(metriques["perdua"], 2),
        "puntuacions": puntuacions,
    })

    fitxer = open(FITXER_HISTORIAL, "w", encoding="utf-8")
    json.dump(historial, fitxer, indent=2, ensure_ascii=False)
    fitxer.close()
    return len(historial)
