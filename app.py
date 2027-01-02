"""Materialsuche: Schach nur mit Figurenzählen - interaktive Konzepte-Demo
Sebastian Hanisch - Operations Research und Machine Learning

Alpha-Beta mit reiner Materialbewertung: bester Zug, Wert, Hauptvariante, Knoten je Tiefe, Vergleich mit vollem Minimax.
Rechenkern: `schachkern` (Rust).

Lauffähig mit: streamlit run app.py
"""
# ruff: noqa: E402  (die Hilfsimporte stehen absichtlich hinter dem ersten Aufruf von modul_frisch)

import streamlit as st

import modul_frisch

modul_frisch.aktualisieren(__file__)      # vor den Hilfsimporten: nach einem Update neu laden, bevor einzelne Namen importiert werden

import msu_algorithm as A
import msu_constants as C
import msu_evaluation as E
from msu_layout import dunkles_design, kopf_css
from msu_presets import bounds, init_session_state_defaults, load_permalink_settings, sidebar_presets, sync_query_params
from msu_visualization import erste_zuege_balken, knoten_linien
from schach_brett import am_zug, brett, notation, variante_text
from schach_pdf import bericht
from schach_wert import ist_matt, wert_text, zahl

modul_frisch.aktualisieren(__file__)      # zweiter Aufruf: Stand der eben erst geladenen Hilfsmodule merken

st.set_page_config(page_title="Materialsuche – Sebastian Hanisch", layout="wide")


@st.cache_data(show_spinner="Suche …", max_entries=200)
def _suche(stellung, zuege, tiefe):
    return A.suche(stellung, zuege, tiefe)


@st.cache_data(show_spinner="Rechne alles durch (Minimax) …", max_entries=100)
def _minimax(stellung, zuege, tiefe):
    return A.minimax_verlauf(stellung, zuege, tiefe)


@st.cache_data(show_spinner="Bewerte jeden ersten Zug …", max_entries=200)
def _erste_zuege(stellung, zuege, tiefe):
    return A.erste_zuege(C.STELLUNGEN[stellung][1], tiefe, zuege)


# Fester Kopf: nur der Titel bleibt beim Scrollen oben (Stylesheet in msu_layout.py).
st.html(kopf_css(dunkles_design()))
with st.container(key="kopf"):
    st.title("🔎 Materialsuche: Schach nur mit Figurenzählen")
st.markdown(
    """
Eine ganz einfache Schachengine rechnet **alle Züge und Antworten** bis zu einer festen Tiefe durch und zählt am Ende nur das **Material**: Bauer 1,
Springer 3,2, Läufer 3,3, Turm 5, Dame 9. **Alpha-Beta** spart dabei Äste, die das Ergebnis nicht mehr ändern können. Sehen Sie, wie weit das
reicht – und wo die Engine nicht weiß, was sie tun soll. Weiter unten: zwei Experimente, **🚧 Wo die Materialsuche versagt** und die
**📐 Mathematische Formulierung**.
"""
)

with st.expander("So funktioniert die Materialsuche", expanded=True):
    st.markdown(
        """
1. **Bewerten:** eigene Figurenwerte minus gegnerische, in Bauern. Matt zählt mehr als jedes Material.
2. **Vorausschauen:** Jede Seite wählt den für sie besten Zug; der Wert einer Stellung ist der beste Wert, den man gegen die beste Antwort erreicht.
3. **Abschneiden (Alpha-Beta):** Ist ein Zug schon widerlegt, müssen seine übrigen Antworten nicht mehr angesehen werden. Am Ergebnis ändert das
   nichts, nur an der Zahl der Knoten. Ausführlich in der Demo [Alpha-Beta](https://sebastianhanisch-alpha-beta-demo.streamlit.app/).
4. **Wählen:** Gespielt wird der Zug mit dem besten Wert. Haben mehrere denselben, gewinnt der, den die Engine zuerst ansieht.
        """
    )

st.caption("🔗 Die Adresszeile oben spiegelt Stellung und Tiefe wider – einfach kopieren, um ein Szenario zu teilen.")

load_permalink_settings()
init_session_state_defaults()

with st.sidebar:
    sidebar_presets()  # Schnellstart oben, das aktive Preset ist hervorgehoben
    st.header("⚙️ Einstellungen")
    stellung = st.selectbox("Stellung", list(C.STELLUNGEN), format_func=lambda k: C.STELLUNGEN[k][0], key="stellung_select")
    tiefe = st.slider("Suchtiefe (Halbzüge)", *bounds("tiefe_slider"), key="tiefe_slider",
                      help="So viele Züge hintereinander rechnet die Engine. Ein Halbzug ist ein Zug einer Seite.")

sync_query_params({"stellung_select": stellung, "tiefe_slider": int(tiefe)})
tiefe = int(tiefe)

if st.session_state.get("msu_fuer") != stellung:
    st.session_state["msu_fuer"] = stellung
    st.session_state["msu_zuege"] = []
zuege = tuple(st.session_state.setdefault("msu_zuege", []))

stand = A.stand(stellung, zuege)
fen = stand["fen"]
legal = stand["legal"]
ende = stand["ende"]
ergebnis = None if ende else _suche(stellung, zuege, tiefe)


def _ziehen(zug):
    st.session_state["msu_zuege"] = [*st.session_state["msu_zuege"], zug]


def _zurueck(alle):
    st.session_state["msu_zuege"] = [] if alle else st.session_state["msu_zuege"][:-1]


# --- Brett ---------------------------------------------------------------------------------------------------------------------------------

st.markdown("## ♞ Brett")
links, rechts = st.columns([3, 2])
with links:
    variante = ergebnis["variante"] if ergebnis else []
    st.plotly_chart(brett(fen, letzter=zuege[-1] if zuege else None, pfeile=tuple(variante[:3])), width="stretch", key="msu_brett",
                    config={"displayModeBar": False})
    st.caption("Pfeile: die ersten Züge der Variante, die die Engine für beide Seiten erwartet (1 = ihr Zug).")
with rechts:
    st.markdown(f"**Am Zug:** {am_zug(fen)}" + (" · **Schach!**" if stand["schach"] else ""))
    if ende:
        st.info({
            "matt": "**Schachmatt.**",
            "patt": "**Patt** – remis.",
            "50": "**50-Züge-Regel** – remis.",
            "dreifach": "**Dreimal dieselbe Stellung** – remis.",
            "material": "**Zu wenig Material** – remis.",
        }[ende])
    else:
        st.markdown(f"**Die Engine würde spielen:** {notation(fen, ergebnis['zug'])}")
        st.button("Engine zieht diesen Zug", on_click=_ziehen, args=(ergebnis["zug"],), width="stretch", key="msu_engine", type="primary")
        eigener = st.selectbox("Oder selbst ziehen", sorted(legal), format_func=lambda z: notation(fen, z), key=f"msu_zugwahl_{stellung}_{len(zuege)}")
        st.button("Ziehen", on_click=_ziehen, args=(eigener,), width="stretch", key="msu_ziehen")
    b1, b2 = st.columns(2)
    b1.button("Zug zurück", on_click=_zurueck, args=(False,), disabled=not zuege, width="stretch", key="msu_zurueck")
    b2.button("Von vorn", on_click=_zurueck, args=(True,), disabled=not zuege, width="stretch", key="msu_vorn")
    if zuege:
        st.caption("Gespielt: " + " · ".join(variante_text(C.STELLUNGEN[stellung][1], list(zuege))))

# --- Ergebnis ------------------------------------------------------------------------------------------------------------------------------

st.markdown(f"## 🎯 Ergebnis bei Tiefe {tiefe}")
if ende:
    st.info("Die Partie ist zu Ende; „Zug zurück“ oder „Von vorn“ setzt die Suche fort.")
else:
    m1, m2, m3 = st.columns(3)
    m1.metric("Bester Zug", notation(fen, ergebnis["zug"]))
    m2.metric("Wert für die Seite am Zug", wert_text(ergebnis["wert"]))
    m3.metric("Angesehene Knoten", zahl(ergebnis["knoten"]))
    st.markdown("**Erwartete Zugfolge:** " + " ".join(variante_text(fen, ergebnis["variante"])))
    if ergebnis["tiefe"] < tiefe:
        st.caption(f"Ein Matt ist schon bei Tiefe {ergebnis['tiefe']} gefunden; tiefer muss die Engine nicht suchen.")

    mm = {v[0]: v[3] for v in _minimax(stellung, zuege, tiefe)}
    tabelle = [
        {"Tiefe": t, "Bester Zug": notation(fen, z), "Wert": wert_text(w), "Variante": " ".join(variante_text(fen, pv)),
         "Knoten": zahl(n), "Knoten ohne Abschneiden": zahl(mm[t]) if t in mm else "–"}
        for t, z, w, n, _, pv in ergebnis["verlauf"]
    ]
    st.dataframe(tabelle, hide_index=True, width="stretch")
    st.caption("Knoten jeweils zusammen mit allen flacheren Tiefen davor, denn die Engine vertieft schrittweise. "
               f"„Ohne Abschneiden“ (volles Minimax) wird bis Tiefe {C.MINIMAX_BIS} gerechnet.")
    tiefen = [v[0] for v in ergebnis["verlauf"]]
    st.plotly_chart(knoten_linien(tiefen, [v[3] for v in ergebnis["verlauf"]], [mm.get(t) for t in tiefen]), width="stretch", key="msu_knoten",
                    config={"displayModeBar": False})

    erste = _erste_zuege(stellung, zuege, tiefe)
    bestwert = max(z[1] for z in erste)
    zeilen = [
        {"zug": notation(fen, z), "wert": max(-12.0, min(12.0, w / 100)), "text": wert_text(w), "bester": w == bestwert}
        for z, w, _, _ in sorted(erste, key=lambda e: (-e[1], e[0]))
    ]
    st.markdown("**Jeder erste Zug einzeln bewertet**")
    st.plotly_chart(erste_zuege_balken(zeilen), width="stretch", key="msu_erste", config={"displayModeBar": False})
    st.caption(f"Blau: {sum(z['bester'] for z in zeilen)} von {len(zeilen)} Zügen mit dem besten Wert. "
               "Werte über ±12 Bauern (auch Matt) sind im Diagramm abgeschnitten.")
    st.download_button(
        "📄 Ergebnis als PDF",
        data=lambda: bericht(
            "Materialsuche", fen,
            [f"Stellung: {C.STELLUNGEN[stellung][0]}", f"FEN: {fen}", f"Tiefe: {tiefe}", f"Bester Zug: {notation(fen, ergebnis['zug'])}",
             f"Wert: {wert_text(ergebnis['wert'])}", "Variante: " + " ".join(variante_text(fen, ergebnis["variante"])),
             f"Knoten: {zahl(ergebnis['knoten'])}"],
            ["Tiefe", "Bester Zug", "Wert", "Knoten"],
            [[r["Tiefe"], r["Bester Zug"], r["Wert"], r["Knoten"]] for r in tabelle],
        ),
        file_name="materialsuche.pdf", mime="application/pdf", key="msu_pdf",
    )

# --- Kernfrage -----------------------------------------------------------------------------------------------------------------------------

st.markdown("## ❓ Kernfrage: Wie spielt eine Engine, die nur Material zählt?")
if ende:
    st.info("Am Ende einer Partie gibt es nichts zu wählen.")
else:
    gut = E.beste(erste)
    art, text = E.verdikt(erste, tiefe, [notation(fen, z[0]) for z in gut])
    getattr(st, art)(text)
    if not ist_matt(bestwert) and tiefe > 1:
        davor = ergebnis["verlauf"][tiefe - 2][2]
        if davor != ergebnis["wert"]:
            st.caption(f"Bei Tiefe {tiefe - 1} lag der Wert noch bei {wert_text(davor)}: Die Engine sieht nur bis zum Rand ihrer Tiefe.")

st.markdown("---")

# --- Experimente ---------------------------------------------------------------------------------------------------------------------------

st.subheader("🔬 Experiment: Wie oft weiß die Materialsuche, was sie will?")
gleich = E.lade("gleichstand.json")
st.caption(f"{gleich[0]['stellungen']} Stellungen nach je sechs zufälligen Halbzügen, ungefähr ausgeglichen; vorab gerechnet (tools/messen.py).")
st.dataframe(
    [{"Tiefe": z["tiefe"], "Gleich gut (Median)": str(z["median_gleich"]).replace(".0", "").replace(".", ","), "Alle gleich": z["alle_gleich"],
      "10 und mehr": z["mindestens_zehn"], "Nur einer": z["eindeutig"], "Zugwechsel": "–" if z["wechsel"] is None else str(z["wechsel"])}
     for z in gleich],
    hide_index=True, width="stretch",
)
st.caption("Je Tiefe: wie viele erste Züge sich den besten Wert teilen (Median), in wie vielen Stellungen alle, 10 und mehr oder nur einer "
           "am besten ist, und in wie vielen der gewählte Zug ein anderer ist als bei der Tiefe davor.")
art, text = E.verdikt_gleichstand(gleich)
getattr(st, art)(text)

st.subheader("🔬 Experiment: Was spart das Abschneiden?")
knoten = E.lade("knoten.json")
st.caption("Knoten zusammengezählt über zwölf feste Stellungen; volles Minimax nur bis Tiefe 4 gerechnet.")
st.dataframe(
    [{"Tiefe": z["tiefe"], "Alpha-Beta": zahl(z["alpha_beta"]), "Volles Minimax": "–" if z["minimax"] is None else zahl(z["minimax"]),
      "Faktor": "–" if E.faktor(z) is None else f"{E.faktor(z):.1f}".replace(".", ",")} for z in knoten],
    hide_index=True, width="stretch",
)
art, text = E.verdikt_knoten(knoten)
getattr(st, art)(text)

st.markdown("---")

# --- Grenzen -------------------------------------------------------------------------------------------------------------------------------

st.subheader("🚧 Wo die Materialsuche versagt")
st.markdown(
    """
| Schwäche | Was passiert | Wer setzt an |
|---|---|---|
| **Rand der Tiefe** | Ein Abtausch, der mitten im Schlagen endet, kann falsch bewertet werden (Preset „Am Rand der Tiefe“) | Stück **Ruhesuche** |
| **Kein Plan** | In ruhigen Stellungen sind oft viele Züge gleich gut | Stück **Stellung bewerten** |
| **Kosten** | Jede Tiefe mehr vervielfacht die Knoten | Stücke **Zugsortierung**, **Stellungen merken** |
"""
)

st.markdown("---")

with st.expander("📐 Mathematische Formulierung"):
    st.markdown(
        r"""
**Bewertung.** $B(s) = \sum_{f \in F_\text{eigen}(s)} w_f - \sum_{f \in F_\text{gegner}(s)} w_f$ mit $w$ = (100, 320, 330, 500, 900) für Bauer,
Springer, Läufer, Turm, Dame; der König zählt nicht.

**Negamax** bis zur Tiefe $d$ im Abstand $p$ von der Wurzel, $L(s)$ die erlaubten Züge:
$$V(s, d, p) = \begin{cases} 0 & \text{Remis nach Regel } (p > 0) \\ B(s) & d = 0 \\ -30000 + p & L(s) = \emptyset,\ \text{Schach} \\ 0 & L(s) = \emptyset,\ \text{kein Schach} \\ \max_{z \in L(s)} -V(z(s), d-1, p+1) & \text{sonst.} \end{cases}$$
Remis nach Regel: 50 Züge (ein Matt geht vor), Wiederholung einer Stellung oder höchstens eine Leichtfigur. Weil am Rand ($d = 0$) nur gezählt wird, erkennt die Suche
ein Matt erst, wenn sie einen Halbzug über das Matt hinaus sieht.

**Alpha-Beta** rechnet denselben Wert, bricht aber ab, sobald ein Zug mindestens $\beta$ erreicht, den Wert, den der Gegner anderswo schon sicher hat.

**Literatur.** C. Shannon, *Programming a Computer for Playing Chess*, 1950: Minimax mit Materialzählung (Dame 9, Turm 5, Läufer und Springer 3,
Bauer 1), dazu Abzüge für Bauernschwächen und ein Zuschlag für Beweglichkeit. Stockfish bewertet heute nur noch mit einem neuronalen Netz; feste Figurenwerte nutzt
es noch zum Sortieren, Beschneiden und Skalieren der Netzausgabe
([evaluate.cpp](https://github.com/official-stockfish/Stockfish/blob/bdd7e18ed883af61cb429931b0ee4e4a908ec05c/src/evaluate.cpp),
[movepick.cpp](https://github.com/official-stockfish/Stockfish/blob/bdd7e18ed883af61cb429931b0ee4e4a908ec05c/src/movepick.cpp),
[search.cpp](https://github.com/official-stockfish/Stockfish/blob/bdd7e18ed883af61cb429931b0ee4e4a908ec05c/src/search.cpp)).
        """
    )

st.markdown("---")
st.caption(
    "Diese Demo ist Teil des Portfolios von [Sebastian Hanisch](https://sebastianhanisch.net) – "
    "Operations Research und Machine Learning ([Über mich](https://sebastianhanisch.net/ueber-mich.html)). "
    "Mehr zu den Demos: [Interaktive Demos](https://sebastianhanisch.net/demos.html)."
)
