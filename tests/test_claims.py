"""Jede Zahl aus README, App und Preset-Hilfen wird hier nachgerechnet; die Messdateien werden neu erzeugt und verglichen."""

from pathlib import Path

import pytest

import msu_algorithm as A
import msu_constants as C
import msu_evaluation as E
from tools import messen

README = (Path(__file__).resolve().parent.parent / "README.md").read_text(encoding="utf-8")


def test_knoten_stimmen_mit_der_datei_und_der_readme():
    gespeichert = E.lade("knoten.json")
    assert messen.knoten() == gespeichert
    assert [z["alpha_beta"] for z in gespeichert] == [344, 2164, 32878, 196189, 5863743]
    assert [z["minimax"] for z in gespeichert] == [344, 11586, 389008, 14347348, None]
    for z in gespeichert:
        ab = f"{z['alpha_beta']:,}".replace(",", ".")
        mm = "–" if z["minimax"] is None else f"{z['minimax']:,}".replace(",", ".")
        assert f"| {z['tiefe']} | {ab} | {mm} |" in README
    assert round(E.faktor(gespeichert[3])) == 73 and "1/73" in README


def test_gleichstand_stimmt_mit_der_datei_und_der_readme():
    gespeichert = E.lade("gleichstand.json")
    assert messen.gleichstand() == gespeichert
    assert [z["alle_gleich"] for z in gespeichert] == [111, 9, 2, 8]
    assert [z["median_gleich"] for z in gespeichert] == [20, 18, 3.5, 5]
    assert [z["wechsel"] for z in gespeichert] == [None, 85, 122, 80]
    for z in gespeichert:
        median = f"{z['median_gleich']:g}".replace(".", ",")
        wechsel = "–" if z["wechsel"] is None else z["wechsel"]
        assert f"| {z['tiefe']} | {median} | {z['alle_gleich']} | {z['eindeutig']} | {wechsel} |" in README


def test_die_presets_zeigen_was_ihre_hilfe_sagt():
    def erste(name):
        p = C.PRESETS[name]
        return A.erste_zuege(C.STELLUNGEN[p["stellung"]][1], p["tiefe"])

    start = erste("Startstellung (Voreinstellung)")
    assert len(start) == 20 and len(E.beste(start)) == 20
    gabel = C.STELLUNGEN["gabel"][1]
    assert [z[0] for z in E.beste(A.erste_zuege(gabel, 3))] == ["d5c7"]
    flach = A.suche("gabel", (), 2)
    assert flach["wert"] == -180 and flach["zug"] != "d5c7"  # bei Tiefe 2 ist der Turmgewinn noch nicht zu sehen
    assert len(E.beste(erste("Matt in 1 übersehen"))) == len(erste("Matt in 1 übersehen"))  # Matt und Nichtmatt sehen gleich aus
    assert max(z[1] for z in erste("Matt in 2 erst ab Tiefe 4")) > 29000
    assert max(z[1] for z in A.erste_zuege(C.STELLUNGEN["matt2"][1], 3)) < 29000
    rand = E.beste(erste("Am Rand der Tiefe"))
    assert [(z[0], z[1]) for z in rand] == [("d2d5", 800)]
    assert "d2d5" not in [z[0] for z in E.beste(A.erste_zuege(C.STELLUNGEN["bauer"][1], 2))]


@pytest.mark.parametrize("stellung, ohne, mit", [("matt1", 1, 2), ("matt2", 3, 4)])
def test_matt_wird_erst_einen_halbzug_spaeter_gesehen(stellung, ohne, mit):
    assert A.suche(stellung, (), ohne)["wert"] < 29000 < A.suche(stellung, (), mit)["wert"]
