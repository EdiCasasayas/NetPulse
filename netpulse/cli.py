# Menu de la terminal i com es mostra l'informe

from netpulse import analyzer, io_handler, recommender, scorer, storage

CONNECTION_TYPES = {"1": "Wi-Fi", "2": "Ethernet", "3": "Mòbil"}


def run_analysis(path, connection_type=None):
    # fitxer -> metriques -> puntuacio -> recomanacions
    session = io_handler.load_session(path, connection_type)
    metrics = analyzer.analyze(session)
    evaluations = scorer.evaluate_all(metrics)
    return recommender.build_report(session, metrics, evaluations)


def print_report(report):
    m = report.metrics
    print("\n" + "=" * 52)
    print(f" NetPulse · {report.session.source} ({report.session.connection_type})")
    print("=" * 52)
    print(f" Latència mitjana : {m.avg_ms:8.2f} ms")
    print(f" Latència mín/màx : {m.min_ms:8.2f} / {m.max_ms:.2f} ms")
    print(f" Jitter           : {m.jitter_ms:8.2f} ms")
    print(f" Paquets perduts  : {m.lost}/{m.sent} ({m.loss_pct():.1f} %)")
    print("-" * 52)
    print(f" {'Perfil':<15}{'Puntuació':>10}   Categoria")
    for ev in report.evaluations:
        print(f" {ev.profile:<15}{ev.score:>10.1f}   {ev.category}")
    print("-" * 52)
    print(" Recomanacions:")
    for tip in report.recommendations:
        print("  - " + tip)
    print()


def ask_connection_type():
    while True:
        op = input("Tipus de connexió (1 Wi-Fi, 2 Ethernet, 3 Mòbil, Enter = del fitxer): ").strip()
        if op == "":
            return None
        if op in CONNECTION_TYPES:
            return CONNECTION_TYPES[op]
        print("Opció no vàlida, torna-ho a provar.")


def menu():
    while True:
        print("\n=== NetPulse ===")
        print("1. Analitzar un fitxer (CSV o JSON)")
        print("2. Veure l'historial")
        print("0. Sortir")
        op = input("Tria una opció: ").strip()
        if op == "1":
            path = input("Ruta del fitxer: ").strip().strip('"')
            conn = ask_connection_type()
            try:
                report = run_analysis(path, conn)
            except (FileNotFoundError, io_handler.TraceFormatError) as e:
                print(f"Error: {e}")
                continue
            print_report(report)
            if input("Vols desar-ho a l'historial? (s/n): ").strip().lower() == "s":
                n = storage.save_report(report)
                print(f"Desat. L'historial té {n} anàlisis.")
        elif op == "2":
            history = storage.load_history()
            if not history:
                print("L'historial és buit.")
            for h in history:
                print(f" {h['data']}  {h['fitxer']:<22} {h['connexio']:<10} {h['puntuacions']}")
        elif op == "0":
            print("Fins aviat!")
            break
        else:
            print("Opció no vàlida.")
