"""Jeder Zweig der Verdikte, mit Zuglisten von Hand."""

import msu_evaluation as E


def _zuege(*werte):
    return [(f"z{i}", w, [], 1) for i, w in enumerate(werte)]


def test_alle_zuege_gleich():
    art, text = E.verdikt(_zuege(0, 0, 0), 4, ["a", "b", "c"])
    assert art == "warning" and "Alle 3 Züge" in text
    assert "der beste aus Tiefe 3" in text
    assert "der erste erzeugte" in E.verdikt(_zuege(0, 0, 0), 1, ["a", "b", "c"])[1]


def test_mehrere_gleich_gute():
    art, text = E.verdikt(_zuege(100, 100, 100, 100, 0), 3, ["a", "b", "c", "d"])
    assert art == "info" and "4 von 5" in text and "a, b, c und weitere" in text


def test_ein_bester_zug():
    art, text = E.verdikt(_zuege(320, 0, -100), 3, ["Sd5–c7"])
    assert art == "success" and "Sd5–c7 ist als einziger Zug am besten (+3,2 bei Tiefe 3)" in text


def test_matt_einzahl_und_mehrzahl():
    assert E.verdikt(_zuege(29999, 0), 2, ["a"])[1].startswith("Sie sieht das Matt: a setzt in 1 Zug matt.")
    assert E.verdikt(_zuege(29997, 29997, 0), 4, ["a", "b"])[1].startswith("Sie sieht das Matt: a, b setzen in 2 Zügen matt.")


def test_matt_gegen_die_seite_am_zug():
    art, text = E.verdikt(_zuege(-29998, -29998), 3, ["a", "b"])
    assert art == "error" and "wird in 1 matt" in text


def test_ein_einziger_erlaubter_zug():
    assert E.verdikt(_zuege(-500), 2, ["a"])[0] == "success"


def test_verdikte_der_messreihen():
    knoten = [{"tiefe": 1, "alpha_beta": 10, "minimax": 10}, {"tiefe": 2, "alpha_beta": 20, "minimax": 400},
              {"tiefe": 3, "alpha_beta": 90, "minimax": None}]
    text = E.verdikt_knoten(knoten)[1]
    assert "Tiefe 2 nur 1/20" in text and "von 20 auf 90 Knoten bei Tiefe 3" in text
    gleich = [{"tiefe": t, "stellungen": 9, "median_gleich": 3.5, "alle_gleich": t, "wechsel": t} for t in (1, 2, 3)]
    text = E.verdikt_gleichstand(gleich)[1]
    assert "in 1 von 9" in text and "im Median noch 3,5" in text and "Tiefe 2 in 3 Stellungen" in text
