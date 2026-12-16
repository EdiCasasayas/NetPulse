# Calcul de latencia, jitter i perdua de paquets

from netpulse.models import NetworkMetrics


def average(values):
    total = 0
    for v in values:
        total = total + v
    return total / len(values)


def jitter(latencies):
    # mitjana de les diferencies entre latencies seguides (com a L2)
    if len(latencies) < 2:
        return 0.0
    diffs = []
    for i in range(1, len(latencies)):
        diffs.append(abs(latencies[i] - latencies[i - 1]))
    return average(diffs)


def analyze(session):
    lat = session.latencies()
    sent = session.sent_count()
    lost = session.lost_count()
    if len(lat) == 0:
        # s'han perdut tots, no es pot calcular res
        return NetworkMetrics(0.0, 0.0, 0.0, 0.0, sent, lost)
    return NetworkMetrics(average(lat), min(lat), max(lat), jitter(lat), sent, lost)
