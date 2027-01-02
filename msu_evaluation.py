"""Kennzahlen und Verdikte (reine Funktionen) sowie das Lesen der vorab gerechneten Messreihen."""

from __future__ import annotations

import json
from pathlib import Path

from schach_wert import ist_matt, matt_in, wert_text, zahl

MESSUNG = Path(__file__).resolve().parent / "messung"


def lade(name: str) -> list[dict]:
    return json.loads((MESSUNG / name).read_text(encoding="utf-8"))


def beste(zuege: list[tuple]) -> list[tuple]:
    """Alle ersten Züge, die sich den besten Wert teilen."""
    bester = max(z[1] for z in zuege)
    return [z for z in zuege if z[1] == bester]


def verdikt(zuege: list[tuple], tiefe: int, namen: list[str]) -> tuple[str, str]:
    """(Art, Text) zur Kernfrage „Wie spielt eine Engine, die nur Material zählt?“.

    `zuege`: (Zug, Wert, …) für alle ersten Züge; `namen`: Schreibweise der besten Züge."""
    gut = beste(zuege)
    wert = gut[0][1]
    k, n = len(gut), len(zuege)
    liste = ", ".join(namen[:3]) + (" und weitere" if len(namen) > 3 else "")
    if ist_matt(wert):
        if wert > 0:
            verb, dauer = "setzt" if k == 1 else "setzen", "1 Zug" if matt_in(wert) == 1 else f"{matt_in(wert)} Zügen"
            return "success", f"Sie sieht das Matt: {liste} {verb} in {dauer} matt. Ein Matt ist mehr wert als jedes Material."
        return "error", f"Jeder Zug führt ins Matt ({wert_text(wert)}). Die Engine sieht es kommen, kann es aber nicht verhindern."
    if k == n and n > 1:
        if tiefe == 1:
            wahl = "Gespielt wird der, den sie zuerst angesehen hat, also der erste erzeugte – ein Zufall der Reihenfolge, kein Plan."
        else:
            wahl = (f"Gespielt wird der, den sie zuerst angesehen hat: der beste aus Tiefe {tiefe - 1}. "
                    f"Bei Tiefe {tiefe} selbst unterscheidet sie die Züge nicht.")
        return "warning", f"Sie hat keine Meinung: Alle {n} Züge haben bei Tiefe {tiefe} denselben Wert ({wert_text(wert)}). {wahl}"
    if k > 1:
        return "info", (f"{k} von {n} Zügen sind für sie gleich gut ({wert_text(wert)} bei Tiefe {tiefe}), darunter {liste}. "
                        "Zwischen ihnen entscheidet nur die Reihenfolge.")
    return "success", (f"Hier weiß sie, was sie will: {liste} ist als einziger Zug am besten ({wert_text(wert)} bei Tiefe {tiefe}). "
                       "Ob der Wert hält, zeigt erst eine tiefere Suche.")


def faktor(zeile: dict) -> float | None:
    return None if zeile["minimax"] is None else zeile["minimax"] / zeile["alpha_beta"]


def verdikt_knoten(zeilen: list[dict]) -> tuple[str, str]:
    mit = [z for z in zeilen if z["minimax"] is not None]
    letzte = mit[-1]
    return "info", (f"Alpha-Beta liefert denselben Wert wie volles Minimax und braucht bei Tiefe {letzte['tiefe']} nur 1/{faktor(letzte):.0f} der Knoten "
                    f"({zahl(letzte['alpha_beta'])} statt {zahl(letzte['minimax'])}). Trotzdem wächst auch das von Tiefe zu Tiefe stark: "
                    f"von {zahl(zeilen[-2]['alpha_beta'])} auf {zahl(zeilen[-1]['alpha_beta'])} Knoten bei Tiefe {zeilen[-1]['tiefe']}.")


def verdikt_gleichstand(zeilen: list[dict]) -> tuple[str, str]:
    eins, drei = zeilen[0], zeilen[2]
    return "info", (f"Bei Tiefe 1 sind in {eins['alle_gleich']} von {eins['stellungen']} Eröffnungsstellungen alle Züge gleich gut. Tiefer suchen hilft "
                    f"nur teilweise: Bei Tiefe {drei['tiefe']} teilen sich im Median noch {str(drei['median_gleich']).replace('.', ',')} Züge den besten Wert, "
                    f"und der gewählte Zug wechselt gegenüber Tiefe {drei['tiefe'] - 1} in {drei['wechsel']} Stellungen.")


def knoten_je_zug_tiefe(verlauf: list[tuple]) -> dict[int, int]:
    """Aufsummierte Knoten je Tiefe aus dem Suchverlauf."""
    return {v[0]: v[3] for v in verlauf}
