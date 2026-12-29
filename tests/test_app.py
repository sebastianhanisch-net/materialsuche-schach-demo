"""AppTest: Standard, jedes Preset, jede Stellung, jeder Knopf, Ziehen, Spielende, Permalink."""

import os

import pytest
from streamlit.testing.v1 import AppTest

import msu_constants as C

APP = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "app.py")
TIMEOUT = int(os.environ.get("APPTEST_TIMEOUT", "300"))


def _app(**adresse) -> AppTest:
    at = AppTest.from_file(APP, default_timeout=TIMEOUT)
    for k, v in adresse.items():
        at.query_params[k] = v
    at.run()
    assert not at.exception, [str(e.value) for e in at.exception]
    return at


def _werte(at):
    return [m.value for m in at.metric]


def test_start():
    at = _app()
    assert _werte(at) == ["Sb1–a3", "0,0", "2.983"]
    assert any("Alle 20 Züge" in w.value for w in at.warning)


@pytest.mark.parametrize("name", list(C.PRESETS))
def test_jedes_preset_laeuft(name):
    at = _app()
    at.sidebar.button(key=f"preset_{name}").click().run()
    assert not at.exception


@pytest.mark.parametrize("stellung", list(C.STELLUNGEN))
def test_jede_stellung_laeuft(stellung):
    at = _app()
    at.sidebar.selectbox(key="stellung_select").set_value(stellung).run()
    assert not at.exception


@pytest.mark.parametrize("tiefe", [C.TIEFE_MIN, C.TIEFE_MAX])
def test_tiefe_an_den_grenzen(tiefe):
    assert _app(tiefe=str(tiefe), pos="gabel")


def test_jeder_knopf_im_hauptbereich_laeuft():
    anzahl = len(_app().main.button)
    for i in range(anzahl):
        at = _app()
        if at.main.button[i].disabled:
            continue
        at.main.button[i].click().run()
        assert not at.exception


def test_engine_zieht_und_zurueck():
    at = _app(pos="gabel", tiefe="3")
    at.button(key="msu_engine").click().run()
    assert any("Gespielt:" in c.value and "Sd5–c7" in c.value for c in at.caption)
    at.button(key="msu_zurueck").click().run()
    assert not any("Gespielt:" in c.value for c in at.caption)


def test_bis_zum_matt_spielen():
    at = _app(pos="matt1", tiefe="2")
    at.button(key="msu_engine").click().run()
    assert not at.exception
    assert any("Schachmatt" in i.value for i in at.info)
    assert not at.metric
    at.button(key="msu_vorn").click().run()
    assert at.metric


def test_jeder_erste_zug_kennt_die_gespielten_zuege():
    """Nach Ke1–f2, Ke8–e7, Kf2–e1 ist Ke7–e8 eine Wiederholung: Einzelbewertung und Suche müssen dasselbe sagen."""
    at = _app(pos="bauer", tiefe="3")
    for i, zug in enumerate(("e1f2", "e8e7", "f2e1")):
        at.main.selectbox(key=f"msu_zugwahl_bauer_{i}").set_value(zug).run()
        at.button(key="msu_ziehen").click().run()
        assert not at.exception
    assert _werte(at)[:2] == ["Ke7–e8", "0,0"]
    assert any("Ke7–e8 ist als einziger Zug am besten (0,0" in s.value for s in at.success)


def test_wechsel_der_stellung_beginnt_neu():
    at = _app()
    at.button(key="msu_engine").click().run()
    at.sidebar.selectbox(key="stellung_select").set_value("gabel").run()
    assert not at.exception and not any("Gespielt:" in c.value for c in at.caption)


def test_permalink_begrenzt_und_uebergeht_unsinn():
    at = _app(tiefe="99", pos="gibtsnicht")
    assert at.sidebar.slider(key="tiefe_slider").value == C.TIEFE_MAX
    assert at.sidebar.selectbox(key="stellung_select").value == "start"
