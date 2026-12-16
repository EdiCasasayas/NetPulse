# Recomanacions segons el que surt malament

from netpulse.models import AnalysisReport
from netpulse.scorer import PROFILES

METRIC_LABELS = {"latencia": "latència", "jitter": "jitter", "perdua": "pèrdua de paquets"}
NAMES = {"videojocs": "jugar en línia", "videotrucades": "fer videotrucades", "streaming": "veure streaming"}


def recommend(metrics, evaluations):
    tips = []
    if metrics.sent == metrics.lost:
        return ["No s'ha rebut cap paquet: comprova que el dispositiu tingui connexió."]
    for ev in evaluations:
        if ev.category in ("Deficient", "Crítica"):
            worst = min(ev.subscores, key=ev.subscores.get)
            tips.append(f"Per {NAMES[ev.profile]} la connexió és {ev.category.lower()}; "
                        f"el que més penalitza és: {METRIC_LABELS[worst]}.")
    if metrics.avg_ms > PROFILES["videojocs"]["latencia"][1]:
        tips.append("Latència alta: connecta't per cable o tria un servidor més proper.")
    if metrics.jitter_ms > PROFILES["videotrucades"]["jitter"][0]:
        tips.append("Jitter elevat: evita descàrregues simultànies i allunya't d'interferències Wi-Fi.")
    if metrics.loss_pct() > PROFILES["videojocs"]["perdua"][1]:
        tips.append("Pèrdua de paquets alta: revisa el senyal Wi-Fi, el cablejat o reinicia el router.")
    if not tips:
        tips.append("La connexió és bona per a tots els usos analitzats.")
    return tips


def build_report(session, metrics, evaluations):
    return AnalysisReport(session, metrics, evaluations, recommend(metrics, evaluations))
