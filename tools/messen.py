"""Rechnet die beiden Messreihen der Demo vorab und schreibt sie nach messung/.

    python tools/messen.py

1. gleichstand.json: an 200 zufällig erspielten Eröffnungen je Tiefe 1 bis 4, wie viele erste Züge sich den besten Wert teilen
   und wie oft sich der beste Zug gegenüber der Tiefe davor ändert.
2. knoten.json: Knoten über zwölf feste Stellungen, Alpha-Beta (Tiefe 1 bis 5) gegen volles Minimax (Tiefe 1 bis 4).
"""

import json
import statistics
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import schachkern  # noqa: E402

import msu_algorithm as A  # noqa: E402
import msu_constants as C  # noqa: E402

ERGEBNIS = ROOT / "messung"


def eroeffnungen() -> list[str]:
    zeilen = (ERGEBNIS / "eroeffnungen_200.txt").read_text(encoding="utf-8").split("\n")
    return [schachkern.stand(C.START, z.split())["fen"] for z in zeilen if z]


def gleichstand(tiefen=(1, 2, 3, 4)) -> list[dict]:
    fens = eroeffnungen()
    out, davor = [], None
    for tiefe in tiefen:
        gleich, alle, beste = [], 0, []
        for fen in fens:
            zuege = schachkern.wurzelzuege(fen, C.EINSTELLUNG, tiefe)
            bester = max(z[1] for z in zuege)
            k = sum(z[1] == bester for z in zuege)
            gleich.append(k)
            alle += k == len(zuege)
            beste.append(schachkern.suche(fen, C.EINSTELLUNG, tiefe)["zug"])
        out.append({
            "tiefe": tiefe, "stellungen": len(fens), "median_gleich": statistics.median(gleich), "alle_gleich": alle,
            "mindestens_zehn": sum(k >= 10 for k in gleich), "eindeutig": sum(k == 1 for k in gleich),
            "wechsel": None if davor is None else sum(a != b for a, b in zip(davor, beste)),
        })
        davor = beste
    return out


def knoten() -> list[dict]:
    return [
        {"tiefe": t, "alpha_beta": A.knoten_je_tiefe(C.EINSTELLUNG, t),
         "minimax": A.knoten_je_tiefe(C.MINIMAX, t) if t <= C.MINIMAX_BIS else None}
        for t in range(C.TIEFE_MIN, C.TIEFE_MAX + 1)
    ]


if __name__ == "__main__":
    for name, daten in (("gleichstand.json", gleichstand()), ("knoten.json", knoten())):
        (ERGEBNIS / name).write_text(json.dumps(daten, indent=1) + "\n", encoding="utf-8", newline="\n")
        print(name, json.dumps(daten))
