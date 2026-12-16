# Proves del programa
# s'executa amb: python proves.py
# Cada prova crida una funcio amb unes dades que coneixem i comprova
# que el resultat es el que hem calculat a ma.

import json

from netpulse import analyzer, io_handler, scorer, cli

resultats = []  # True si la prova va be, False si falla


def comprovar(nom, obtingut, esperat):
    # Compara el que ha retornat el programa amb el que esperavem
    if obtingut == esperat:
        print(f"OK     {nom}")
        resultats.append(True)
    else:
        print(f"FALLA  {nom}: s'esperava {esperat} i ha sortit {obtingut}")
        resultats.append(False)


def crear_fitxer(nom, text):
    # Crea un fitxer petit nomes per a les proves
    fitxer = open(nom, "w", encoding="utf-8")
    fitxer.write(text)
    fitxer.close()


def nova_sessio(latencies, perduts):
    # Crea una sessio a ma, sense haver de llegir cap fitxer
    return {"fitxer": "prova", "connexio": "prova", "latencies": latencies,
            "enviats": len(latencies) + perduts, "perduts": perduts}


print("--- analyzer ---")
m = analyzer.analitzar(nova_sessio([10, 20, 30], 0))
comprovar("mitjana, mínim i màxim", (m["mitjana"], m["minim"], m["maxim"]), (20, 10, 30))
# |20-10| + |15-20| = 15 -> 15 / 2 = 7.5
comprovar("jitter calculat a mà", analyzer.calcular_jitter([10, 20, 15]), 7.5)
m = analyzer.analitzar(nova_sessio([10, 20], 2))
comprovar("percentatge de pèrdua", m["perdua"], 50)
m = analyzer.analitzar(nova_sessio([], 3))
comprovar("tots els paquets perduts", (m["perdua"], m["mitjana"]), (100, 0))

print("--- scorer ---")
comprovar("límits de la subpuntuació",
          (scorer.subpuntuacio(10, (30, 150)), scorer.subpuntuacio(200, (30, 150)),
           scorer.subpuntuacio(90, (30, 150))), (100, 0, 50))
comprovar("les quatre categories",
          [scorer.categoria(90), scorer.categoria(70), scorer.categoria(50), scorer.categoria(10)],
          ["Excel·lent", "Acceptable", "Deficient", "Crítica"])
perfecta = {"mitjana": 10, "minim": 9, "maxim": 11, "jitter": 1, "enviats": 100, "perduts": 0, "perdua": 0}
categories = []
for r in scorer.puntuar_tots(perfecta):
    categories.append(r["categoria"])
comprovar("connexió perfecta", categories, ["Excel·lent", "Excel·lent", "Excel·lent"])
mitja_perduda = {"mitjana": 10, "minim": 9, "maxim": 11, "jitter": 1, "enviats": 100, "perduts": 50, "perdua": 50}
categories = []
for r in scorer.puntuar_tots(mitja_perduda):
    categories.append(r["categoria"])
comprovar("capping amb un 50 % de pèrdua", categories, ["Crítica", "Crítica", "Crítica"])

print("--- io_handler ---")
# Aqui comprovem que els fitxers dolents donen None i no fan petar el programa
crear_fitxer("prova_l2.csv", "latencia\n12.5\n-1\n14\n")
s = io_handler.llegir_fitxer("prova_l2.csv")
comprovar("CSV amb el format de L2", (s["enviats"], s["perduts"]), (3, 1))
crear_fitxer("prova.json", json.dumps({"connection_type": "Wi-Fi", "samples": [10, None, 12]}))
s = io_handler.llegir_fitxer("prova.json")
comprovar("lectura de JSON", (s["connexio"], s["perduts"]), ("Wi-Fi", 1))
crear_fitxer("prova_erronia.csv", "latency_ms\n12\nabc\n")
comprovar("valor no numèric", io_handler.llegir_fitxer("prova_erronia.csv"), None)
comprovar("fitxer que no existeix", io_handler.llegir_fitxer("no_hi_es.csv"), None)
comprovar("extensió no suportada", io_handler.llegir_fitxer("prova.txt"), None)
crear_fitxer("prova_buida.csv", "")
comprovar("fitxer buit", io_handler.llegir_fitxer("prova_buida.csv"), None)

print("--- flux complet ---")
# Tot el pipeline amb els fitxers d'exemple: el cable ha de guanyar al mobil
eth = cli.fer_analisi("data/ethernet_casa.csv")
mob = cli.fer_analisi("data/mobil_4g.json")
millor = True
for i in range(3):  # els 3 perfils; eth[2] son els resultats de puntuar_tots()
    if eth[2][i]["puntuacio"] <= mob[2][i]["puntuacio"]:
        millor = False
comprovar("Ethernet puntua millor que mòbil", millor, True)

print()
print(f"Resultat: {resultats.count(True)} correctes, {resultats.count(False)} fallades")
