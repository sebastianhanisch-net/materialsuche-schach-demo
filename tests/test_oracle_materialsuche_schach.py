"""Orakel: volles Minimax und ein Mattlöser in Python (schach_ref.py, unabhängig geschrieben) gegen die Alpha-Beta-Suche des Rechenkerns."""

import random

import pytest
import schachkern

import msu_algorithm as A
import msu_constants as C
import schach_ref as R


def _zufallsstellungen(anzahl=10, seed=11):
    """Stellungen nach zufälligen Zügen aus den festen Stellungen (ohne Vorgeschichte, als FEN)."""
    zufall = random.Random(seed)
    out = []
    while len(out) < anzahl:
        fen = zufall.choice([f for _, f in C.STELLUNGEN.values()])
        for _ in range(zufall.randint(2, 16)):
            stand = schachkern.stand(fen)
            if stand["ende"]:
                break
            fen = schachkern.stand(fen, [zufall.choice(stand["legal"])])["fen"]
        if not schachkern.stand(fen)["ende"]:
            out.append(fen)
    return out


def _pruefen(fen, tiefe):
    erwartet = R.wurzelwerte(R.Stellung.aus_fen(fen), tiefe)
    erhalten = {z: w for z, w, _, _ in A.erste_zuege(fen, tiefe)}
    assert erhalten == erwartet, (fen, tiefe)
    ergebnis = schachkern.suche(fen, C.EINSTELLUNG, tiefe)
    bester = max(erwartet.values())
    assert erwartet[ergebnis["zug"]] == bester, (fen, tiefe)
    if ergebnis["tiefe"] == tiefe:  # bei einem Matt hört die Suche früher auf
        assert ergebnis["wert"] == bester, (fen, tiefe)


@pytest.mark.parametrize("stellung", list(C.STELLUNGEN))
def test_alle_ersten_zuege_bis_tiefe_2(stellung):
    for tiefe in (1, 2):
        _pruefen(C.STELLUNGEN[stellung][1], tiefe)


@pytest.mark.parametrize("stellung", ["gabel", "matt1", "bauer", "endspiel"])
def test_alle_ersten_zuege_bei_tiefe_3(stellung):
    _pruefen(C.STELLUNGEN[stellung][1], 3)


def test_matt_in_2_bei_tiefe_4():
    _pruefen(C.STELLUNGEN["matt2"][1], 4)


def test_zufaellige_stellungen():
    for fen in _zufallsstellungen():
        _pruefen(fen, 2)


@pytest.mark.parametrize("stellung, zuege_bis_matt, tiefe", [("matt1", 1, 2), ("matt2", 2, 4)])
def test_matt_wie_der_mattloeser(stellung, zuege_bis_matt, tiefe):
    fen = C.STELLUNGEN[stellung][1]
    erwartet = set(R.mattzug(R.Stellung.aus_fen(fen), zuege_bis_matt))
    erste = A.erste_zuege(fen, tiefe)
    assert {z for z, w, _, _ in erste if w >= R.MATT - 2 * zuege_bis_matt} == erwartet and erwartet


def test_matt_geht_der_50_zuege_regel_vor():
    fen = "6k1/5ppp/8/8/8/8/8/R5K1 w - - 99 80"      # Ta1–a8 ist Matt und zugleich der 100. Halbzug ohne Schlag- und Bauernzug
    assert R.wurzelwerte(R.Stellung.aus_fen(fen), 2)["a1a8"] == R.MATT - 1
    _pruefen(fen, 2)
    assert schachkern.suche(fen, C.EINSTELLUNG, 2)["zug"] == "a1a8"


def test_erste_zuege_zaehlen_die_gespielten_zuege_fuer_die_wiederholung_mit():
    """Nach Ke1–f2, Ke8–e7, Kf2–e1 stellt Ke7–e8 die Ausgangsstellung wieder her: Remis (0), obwohl Schwarz eine Dame weniger hat."""
    fen, zuege = C.STELLUNGEN["bauer"][1], ("e1f2", "e8e7", "f2e1")
    werte = {z: w for z, w, _, _ in A.erste_zuege(fen, 3, zuege)}
    ergebnis = A.suche("bauer", zuege, 3)
    assert werte["e7e8"] == 0 and max(werte.values()) == 0
    assert (ergebnis["zug"], ergebnis["wert"]) == ("e7e8", 0)


def test_minimax_und_alpha_beta_waehlen_denselben_zug():
    for _, fen in C.STELLUNGEN.values():
        a = schachkern.suche(fen, C.EINSTELLUNG, 3)
        b = schachkern.suche(fen, C.MINIMAX, 3)
        assert (a["zug"], a["wert"]) == (b["zug"], b["wert"]), fen
        assert a["knoten"] <= b["knoten"]
