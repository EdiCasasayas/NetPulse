# NetPulse

Projecte final de FES (UAB, curs 2026-2027).

NetPulse llegeix una traça de latències (CSV o JSON), calcula la latència, el jitter i la pèrdua de paquets, i puntua la connexió per a tres usos: videojocs, videotrucades i streaming. Al final dona algunes recomanacions.

Versió beta (lliurament 3).

## Com executar-ho

Només cal Python 3.10 o superior, no fa falta instal·lar cap llibreria.

```
python main.py                       # menú
python main.py data/wifi_casa.csv    # analitza un fitxer directament
python -m unittest -v                # proves
```

## Format dels fitxers

- **CSV**: una columna `latency_ms` (o una sola columna, com a L2). Un paquet perdut es posa com a `-1` o amb la cel·la buida.
- **JSON**: `{"connection_type": "Wi-Fi", "samples": [12.1, null, 13.4]}`. Els paquets perduts són `null`.

A `data/` hi ha fitxers d'exemple. `erroni.csv` té un error a propòsit per provar els missatges d'error.

## Estructura

```
main.py
netpulse/
    models.py       classes de dades
    io_handler.py   lectura de CSV i JSON
    analyzer.py     latència, jitter i pèrdua
    scorer.py       puntuació i categories
    recommender.py  recomanacions
    storage.py      historial (data/history.json)
    cli.py          menú
tests/
    test_netpulse.py
```
