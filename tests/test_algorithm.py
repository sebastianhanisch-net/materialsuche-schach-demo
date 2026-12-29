"""Anbindung an den Rechenkern, Stellungen und Werte-Darstellung."""

import pytest

import msu_algorithm as A
import msu_constants as C
import schach_wert as W


@pytest.mark.parametrize("stellung", list(C.STELLUNGEN))
def test_jede_stellung_ist_spielbar_und_die_variante_ist_erlaubt(stellung):
    stand = A.stand(stellung)
    assert stand["legal"] and stand["ende"] is None
    ergebnis = A.suche(stellung, (), 3)
    zuege = ()
    for zug in ergebnis["variante"]:
        assert zug in A.stand(stellung, zuege)["legal"]
        zuege += (zug,)


def test_verlauf_hat_eine_zeile_je_tiefe_mit_wachsenden_knoten():
    verlauf = A.suche("kiwipete", (), 4)["verlauf"]
    assert [v[0] for v in verlauf] == [1, 2, 3, 4]
    knoten = [v[3] for v in verlauf]
    assert knoten == sorted(knoten) and all(v[4] == 0 for v in verlauf)  # ohne Ruhesuche


def test_minimax_wird_nur_bis_zur_grenze_gerechnet():
    assert [v[0] for v in A.minimax_verlauf("gabel", (), 5)] == list(range(1, C.MINIMAX_BIS + 1))


def test_gespielte_zuege_zaehlen():
    assert A.stand("start", ("e2e4",))["fen"].split()[1] == "b"


def test_zwoelf_stellungen_sind_verschieden_und_nicht_zu_ende():
    import schachkern

    assert len(set(C.ZWOELF)) == 12
    assert all(schachkern.stand(f)["ende"] is None for f in C.ZWOELF)


@pytest.mark.parametrize("wert, text", [
    (0, "0,0"), (320, "+3,2"), (-180, "-1,8"), (W.MATT - 1, "Matt in 1"), (W.MATT - 3, "Matt in 2"), (-W.MATT + 2, "wird in 1 matt"),
    (-W.MATT, "matt"),
])
def test_wert_text(wert, text):
    assert W.wert_text(wert) == text
