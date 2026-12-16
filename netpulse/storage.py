# storage.py
# Guarda les analisis en un historial (data/history.json) per poder-les
# consultar despres (RF-07).

import json                    # per llegir i escriure fitxers JSON
from datetime import datetime  # per saber la data i l'hora actual

FITXER_HISTORIAL = "data/history.json"


def carregar_historial():
    # Retorna la llista d'analisis guardades (o una llista buida)
    try:
        fitxer = open(FITXER_HISTORIAL, "r", encoding="utf-8")
    except FileNotFoundError:
        return []  # encara no s'ha desat cap analisi
    try:
        historial = json.load(fitxer)  # converteix el JSON en una llista de Python
    except ValueError:
        historial = []  # si el fitxer esta malament comencem de zero
    fitxer.close()
    return historial


def desar_analisi(sessio, metriques, resultats):
    # Afegeix l'analisi actual al final de l'historial
    historial = carregar_historial()

    # Diccionari amb la puntuacio de cada perfil, p. ex. {"videojocs": 39.9, ...}
    puntuacions = {}
    for resultat in resultats:
        puntuacions[resultat["perfil"]] = resultat["puntuacio"]

    nom = sessio["fitxer"].split("/")[-1]  # nomes el nom, sense la carpeta
    historial.append({
        "data": datetime.now().strftime("%Y-%m-%d %H:%M"),
        "fitxer": nom,
        "connexio": sessio["connexio"],
        "latencia": round(metriques["mitjana"], 2),
        "jitter": round(metriques["jitter"], 2),
        "perdua": round(metriques["perdua"], 2),
        "puntuacions": puntuacions,
    })

    # Tornem a escriure tot l'historial al fitxer ("w" = sobreescriure)
    fitxer = open(FITXER_HISTORIAL, "w", encoding="utf-8")
    json.dump(historial, fitxer, indent=2, ensure_ascii=False)
    fitxer.close()
    return len(historial)  # quantes analisis hi ha guardades
