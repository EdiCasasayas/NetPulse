# Lectura dels fitxers CSV i JSON

import csv
import json
import os

from netpulse.models import ConnectionSession, PacketSample

# maneres d'indicar que un paquet s'ha perdut
LOST_MARKERS = ("-1", "", "lost", "perdut", "none", "null")


class TraceFormatError(Exception):
    pass


def _parse_latency(value, line):
    if value is None:
        return None
    text = str(value).strip().lower()
    if text in LOST_MARKERS:
        return None
    try:
        latency = float(text.replace(",", "."))
    except ValueError:
        raise TraceFormatError(f"Valor no numèric a la línia {line}: '{value}'")
    if latency == -1:
        return None
    if latency < 0:
        raise TraceFormatError(f"Latència negativa a la línia {line}: {latency}")
    return latency


def load_csv(path):
    # columna latency_ms, o una sola columna com al CSV de L2
    samples = []
    with open(path, newline="", encoding="utf-8") as f:
        reader = csv.reader(f)
        header = next(reader, None)
        if header is None:
            raise TraceFormatError("El fitxer CSV és buit")
        header = [h.strip().lower() for h in header]
        if "latency_ms" in header:
            col = header.index("latency_ms")
        elif len(header) == 1:
            col = 0
        else:
            raise TraceFormatError("Falta la columna 'latency_ms' a la capçalera")
        for n, row in enumerate(reader, start=2):
            if not row or all(c.strip() == "" for c in row):
                continue  # linia buida
            value = row[col] if col < len(row) else ""
            samples.append(PacketSample(len(samples) + 1, _parse_latency(value, n)))
    return samples, None


def load_json(path):
    # {"connection_type": "wifi", "samples": [12.1, null, ...]}
    with open(path, encoding="utf-8") as f:
        try:
            data = json.load(f)
        except json.JSONDecodeError as e:
            raise TraceFormatError(f"JSON mal format: {e.msg} (línia {e.lineno})")
    if isinstance(data, list):
        raw, conn = data, None
    elif isinstance(data, dict) and isinstance(data.get("samples"), list):
        raw, conn = data["samples"], data.get("connection_type")
    else:
        raise TraceFormatError("El JSON ha de tenir una llista 'samples'")
    samples = []
    for i, item in enumerate(raw, start=1):
        value = item.get("latency_ms") if isinstance(item, dict) else item
        samples.append(PacketSample(i, _parse_latency(value, i)))
    return samples, conn


def load_session(path, connection_type=None):
    if not os.path.isfile(path):
        raise FileNotFoundError(f"No s'ha trobat el fitxer: {path}")
    ext = os.path.splitext(path)[1].lower()
    if ext == ".csv":
        samples, conn = load_csv(path)
    elif ext == ".json":
        samples, conn = load_json(path)
    else:
        raise TraceFormatError("Format no suportat. Fes servir .csv o .json")
    if len(samples) == 0:
        raise TraceFormatError("El fitxer no conté cap paquet")
    return ConnectionSession(path, samples, connection_type or conn or "desconegut")
