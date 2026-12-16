# Menu de la terminal i com es mostra l'informe

from netpulse import io_handler, analyzer, scorer, recommender, storage

TIPUS_CONNEXIO = {"1": "Wi-Fi", "2": "Ethernet", "3": "Mòbil"}


def fer_analisi(nom_fitxer, connexio=None):
    # fitxer -> metriques -> puntuacio -> recomanacions
    sessio = io_handler.llegir_fitxer(nom_fitxer, connexio)
    if sessio is None:
        return None
    metriques = analyzer.analitzar(sessio)
    resultats = scorer.puntuar_tots(metriques)
    consells = recommender.recomanacions(metriques, resultats)
    return sessio, metriques, resultats, consells


def mostrar_informe(sessio, metriques, resultats, consells):
    print()
    print("=" * 50)
    print(f"NetPulse - {sessio['fitxer']} ({sessio['connexio']})")
    print("=" * 50)
    print(f"Latència mitjana: {round(metriques['mitjana'], 2)} ms")
    print(f"Latència mínima:  {round(metriques['minim'], 2)} ms")
    print(f"Latència màxima:  {round(metriques['maxim'], 2)} ms")
    print(f"Jitter:           {round(metriques['jitter'], 2)} ms")
    print(f"Paquets perduts:  {metriques['perduts']} de {metriques['enviats']} ({round(metriques['perdua'], 1)} %)")
    print("-" * 50)
    for resultat in resultats:
        print(f"{resultat['perfil']}: {resultat['puntuacio']} punts -> {resultat['categoria']}")
    print("-" * 50)
    print("Recomanacions:")
    for consell in consells:
        print("  -", consell)
    print()


def demanar_connexio():
    while True:
        opcio = input("Tipus de connexió (1 Wi-Fi, 2 Ethernet, 3 Mòbil, Enter = el del fitxer): ")
        if opcio == "":
            return None
        if opcio in TIPUS_CONNEXIO:
            return TIPUS_CONNEXIO[opcio]
        print("Opció no vàlida, torna-ho a provar.")


def mostrar_historial():
    historial = storage.carregar_historial()
    if len(historial) == 0:
        print("L'historial és buit.")
    for analisi in historial:
        print(f"{analisi['data']}  {analisi['fitxer']}  {analisi['connexio']}  {analisi['puntuacions']}")


def menu():
    while True:
        print()
        print("=== NetPulse ===")
        print("1. Analitzar un fitxer (CSV o JSON)")
        print("2. Veure l'historial")
        print("0. Sortir")
        opcio = input("Tria una opció: ")

        if opcio == "1":
            nom_fitxer = input("Nom del fitxer: ")
            connexio = demanar_connexio()
            resultat = fer_analisi(nom_fitxer, connexio)
            if resultat is None:
                continue
            sessio, metriques, resultats, consells = resultat
            mostrar_informe(sessio, metriques, resultats, consells)
            if input("Vols desar-ho a l'historial? (s/n): ") == "s":
                total = storage.desar_analisi(sessio, metriques, resultats)
                print(f"Desat. L'historial té {total} anàlisis.")
        elif opcio == "2":
            mostrar_historial()
        elif opcio == "0":
            print("Fins aviat!")
            break
        else:
            print("Opció no vàlida.")
