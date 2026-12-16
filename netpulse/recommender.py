# recommender.py
# Genera la llista de recomanacions segons el que ha sortit malament.

from netpulse.scorer import PERFILS  # fem servir els mateixos llindars que el scorer

# Noms "bonics" per mostrar per pantalla
NOMS_METRIQUES = {"latencia": "latència", "jitter": "jitter", "perdua": "pèrdua de paquets"}
NOMS_PERFILS = {"videojocs": "jugar en línia", "videotrucades": "fer videotrucades",
                "streaming": "veure streaming"}


def pitjor_metrica(subs):
    # Retorna el nom de la metrica amb la nota mes baixa
    # (es la que mes "penalitza" la puntuacio)
    pitjor = "latencia"
    for metrica, valor in subs.items():
        if valor < subs[pitjor]:
            pitjor = metrica
    return pitjor


def recomanacions(metriques, resultats):
    consells = []

    # Cas especial: no ha arribat cap paquet
    if metriques["enviats"] == metriques["perduts"]:
        consells.append("No s'ha rebut cap paquet: comprova que el dispositiu tingui connexió.")
        return consells

    # 1) Per cada perfil que surti malament, diem quina metrica en te la culpa
    for resultat in resultats:
        if resultat["categoria"] == "Deficient" or resultat["categoria"] == "Crítica":
            pitjor = pitjor_metrica(resultat["subs"])
            consells.append(f"Per {NOMS_PERFILS[resultat['perfil']]} la connexió és "
                            f"{resultat['categoria'].lower()}; el que més penalitza és: {NOMS_METRIQUES[pitjor]}.")

    # 2) Consells generals segons cada metrica
    # latencia mes alta que el valor dolent dels videojocs (150 ms)
    if metriques["mitjana"] > PERFILS["videojocs"]["latencia"][1]:
        consells.append("Latència alta: connecta't per cable o tria un servidor més proper.")
    # jitter mes alt que el valor bo de les videotrucades (10 ms)
    if metriques["jitter"] > PERFILS["videotrucades"]["jitter"][0]:
        consells.append("Jitter elevat: evita descàrregues simultànies i allunya't d'interferències Wi-Fi.")
    # perdua mes alta que el valor dolent dels videojocs (5 %)
    if metriques["perdua"] > PERFILS["videojocs"]["perdua"][1]:
        consells.append("Pèrdua de paquets alta: revisa el senyal Wi-Fi, el cablejat o reinicia el router.")

    # Si no hi ha cap problema, ho diem
    if len(consells) == 0:
        consells.append("La connexió és bona per a tots els usos analitzats.")
    return consells
