# Historial de les analisis (data/history.json)

import json
import os
from datetime import datetime

DEFAULT_PATH = os.path.join("data", "history.json")


def load_history(path=DEFAULT_PATH):
    if not os.path.isfile(path):
        return []
    try:
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
    except json.JSONDecodeError:
        return []  # si el fitxer esta malament comencem de zero
    return data if isinstance(data, list) else []


def save_report(report, path=DEFAULT_PATH):
    history = load_history(path)
    history.append({
        "data": datetime.now().strftime("%Y-%m-%d %H:%M"),
        "fitxer": os.path.basename(report.session.source),
        "connexio": report.session.connection_type,
        "metriques": report.metrics.to_dict(),
        "puntuacions": {e.profile: e.score for e in report.evaluations},
    })
    folder = os.path.dirname(path)
    if folder:
        os.makedirs(folder, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(history, f, indent=2, ensure_ascii=False)
    return len(history)
