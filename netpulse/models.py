# Classes que es passen entre els moduls


class PacketSample:
    # un paquet: numero de sequencia i latencia en ms (None si s'ha perdut)
    def __init__(self, seq, latency_ms):
        self.seq = seq
        self.latency_ms = latency_ms

    def is_lost(self):
        return self.latency_ms is None


class ConnectionSession:
    def __init__(self, source, samples, connection_type="desconegut"):
        self.source = source
        self.samples = samples
        self.connection_type = connection_type

    def latencies(self):
        # nomes els paquets que han arribat
        return [s.latency_ms for s in self.samples if not s.is_lost()]

    def sent_count(self):
        return len(self.samples)

    def lost_count(self):
        return len([s for s in self.samples if s.is_lost()])


class NetworkMetrics:
    def __init__(self, avg_ms, min_ms, max_ms, jitter_ms, sent, lost):
        self.avg_ms = avg_ms
        self.min_ms = min_ms
        self.max_ms = max_ms
        self.jitter_ms = jitter_ms
        self.sent = sent
        self.lost = lost

    def loss_pct(self):
        if self.sent == 0:
            return 0.0
        return self.lost / self.sent * 100

    def to_dict(self):
        return {
            "avg_ms": round(self.avg_ms, 2),
            "min_ms": round(self.min_ms, 2),
            "max_ms": round(self.max_ms, 2),
            "jitter_ms": round(self.jitter_ms, 2),
            "sent": self.sent,
            "lost": self.lost,
            "loss_pct": round(self.loss_pct(), 2),
        }


class ProfileEvaluation:
    # puntuacio d'un perfil (videojocs, videotrucades o streaming)
    def __init__(self, profile, score, category, subscores):
        self.profile = profile
        self.score = score
        self.category = category
        self.subscores = subscores


class AnalysisReport:
    def __init__(self, session, metrics, evaluations, recommendations):
        self.session = session
        self.metrics = metrics
        self.evaluations = evaluations
        self.recommendations = recommendations
