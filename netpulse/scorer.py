# Puntuacio de 0 a 100 per a cada perfil i categoria

from netpulse.models import ProfileEvaluation

# (valor bo -> 100 punts, valor dolent -> 0 punts)
PROFILES = {
    "videojocs": {
        "latencia": (30, 150), "jitter": (5, 40), "perdua": (0.5, 5),
        "pesos": {"latencia": 0.5, "jitter": 0.3, "perdua": 0.2},
    },
    "videotrucades": {
        "latencia": (80, 300), "jitter": (10, 50), "perdua": (1, 8),
        "pesos": {"latencia": 0.3, "jitter": 0.35, "perdua": 0.35},
    },
    "streaming": {
        "latencia": (150, 600), "jitter": (30, 150), "perdua": (2, 10),
        "pesos": {"latencia": 0.15, "jitter": 0.25, "perdua": 0.6},
    },
}

CATEGORIES = [(85, "Excel·lent"), (65, "Acceptable"), (40, "Deficient"), (0, "Crítica")]
CRITICAL_CAP = 39.9


def subscore(value, good, bad):
    if value <= good:
        return 100.0
    if value >= bad:
        return 0.0
    return 100.0 * (bad - value) / (bad - good)


def category(score):
    for limit, name in CATEGORIES:
        if score >= limit:
            return name
    return "Crítica"


def evaluate_profile(metrics, profile):
    cfg = PROFILES[profile]
    if metrics.sent == metrics.lost:
        subs = {"latencia": 0.0, "jitter": 0.0, "perdua": 0.0}
    else:
        subs = {
            "latencia": subscore(metrics.avg_ms, *cfg["latencia"]),
            "jitter": subscore(metrics.jitter_ms, *cfg["jitter"]),
            "perdua": subscore(metrics.loss_pct(), *cfg["perdua"]),
        }
    score = 0.0
    for name, weight in cfg["pesos"].items():
        score = score + subs[name] * weight
    # si una metrica arriba al valor dolent, com a molt Critica
    if min(subs.values()) == 0.0:
        score = min(score, CRITICAL_CAP)
    score = round(score, 1)
    return ProfileEvaluation(profile, score, category(score), subs)


def evaluate_all(metrics):
    return [evaluate_profile(metrics, p) for p in PROFILES]
