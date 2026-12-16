# Recomanacions segons el que surt malament

from netpulse.scorer import PERFILS

NOMS_METRIQUES = {"latencia": "latència", "jitter": "jitter", "perdua": "pèrdua de paquets"}
NOMS_PERFILS = {"videojocs": "jugar en línia", "videotrucades": "fer videotrucades",
                "streaming": "veure streaming"}


def pitjor_metrica(subs):
    pitjor = "latencia"
    for metrica, valor in subs.items():
        if valor < subs[pitjor]:
            pitjor = metrica
    return pitjor


def recomanacions(metriques, resultats):
    consells = []

    if metriques["enviats"] == metriques["perduts"]:
        consells.append("No s'ha rebut cap paquet: comprova que el dispositiu tingui connexió.")
        return consells

    for resultat in resultats:
        if resultat["categoria"] == "Deficient" or resultat["categoria"] == "Crítica":
            pitjor = pitjor_metrica(resultat["subs"])
            consells.append(f"Per {NOMS_PERFILS[resultat['perfil']]} la connexió és "
                            f"{resultat['categoria'].lower()}; el que més penalitza és: {NOMS_METRIQUES[pitjor]}.")

    if metriques["mitjana"] > PERFILS["videojocs"]["latencia"][1]:
        consells.append("Latència alta: connecta't per cable o tria un servidor més proper.")
    if metriques["jitter"] > PERFILS["videotrucades"]["jitter"][0]:
        consells.append("Jitter elevat: evita descàrregues simultànies i allunya't d'interferències Wi-Fi.")
    if metriques["perdua"] > PERFILS["videojocs"]["perdua"][1]:
        consells.append("Pèrdua de paquets alta: revisa el senyal Wi-Fi, el cablejat o reinicia el router.")

    if len(consells) == 0:
        consells.append("La connexió és bona per a tots els usos analitzats.")
    return consells
