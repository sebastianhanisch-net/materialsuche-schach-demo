"""Materialsuche über den Rechenkern `schachkern` (Rust): was die App braucht, an einer Stelle."""

from __future__ import annotations

import schachkern

import msu_constants as C


def stand(stellung: str, zuege: tuple = ()) -> dict:
    d = schachkern.stand(C.STELLUNGEN[stellung][1], list(zuege))
    d["gespielt"] = list(zuege)
    return d


def suche(stellung: str, zuege: tuple, tiefe: int) -> dict:
    """Alpha-Beta mit Materialzählung; die gespielten Züge zählen für die Wiederholungsregel mit."""
    return schachkern.suche(C.STELLUNGEN[stellung][1], C.EINSTELLUNG, tiefe, 0, list(zuege))


def minimax_verlauf(stellung: str, zuege: tuple, tiefe: int) -> list[tuple]:
    """Je Tiefe (Tiefe, Zug, Wert, Knoten aufsummiert, …) ohne jedes Abschneiden, höchstens bis `MINIMAX_BIS`."""
    return schachkern.suche(C.STELLUNGEN[stellung][1], C.MINIMAX, min(tiefe, C.MINIMAX_BIS), 0, list(zuege))["verlauf"]


def erste_zuege(fen: str, tiefe: int, zuege: tuple = ()) -> list[tuple]:
    """(Zug, Wert, Variante, Knoten) für jeden ersten Zug, jeder Wert exakt. `zuege`: die seit `fen` gespielten Züge; wie bei `suche` zählen
    sie für die Wiederholungsregel mit, bewertet werden die Züge der Stellung danach."""
    return schachkern.wurzelzuege(fen, C.EINSTELLUNG, tiefe, list(zuege))


def knoten_je_tiefe(einstellung: str, tiefe: int) -> int:
    """Summe der Knoten über die zwölf Teststellungen (schrittweises Vertiefen bis `tiefe`)."""
    return sum(schachkern.suche(fen, einstellung, tiefe)["knoten"] for fen in C.ZWOELF)
