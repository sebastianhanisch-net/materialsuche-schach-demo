# Materialsuche: Schach nur mit Figurenzählen – Streamlit-Demo

**[→ Demo live ausprobieren](https://sebastianhanisch-materialsuche-schach-demo.streamlit.app/)**

Stück der Reihe **Schachengine** („Konzepte“) für die Website „Sebastian Hanisch – Operations Research und Machine Learning“. Die Reihe baut eine
kleine Engine Stück für Stück auf. Hier geht es um eine sehr einfache Art zu spielen: vorausrechnen und am Ende Material zählen.

## Warum dieses Problem

Schon Figurenzählen mit ein paar Halbzügen Vorausschau findet kurze Gabeln und Matts, wenn die Tiefe dafür reicht; ein Matt braucht einen Halbzug
mehr Tiefe, als es dauert. Dieselbe Engine weiß in ruhigen Stellungen aber oft nicht, was sie tun soll. **Kernfrage:** Wie spielt eine Engine, die nur Material zählt?

## Modell

Die Bewertung ist die Materialbilanz aus Sicht der Seite am Zug (Bauer 100, Springer 320, Läufer 330, Turm 500, Dame 900, in Hundertsteln eines
Bauern). Gesucht wird mit **Negamax** bis zur Tiefe *d*; Matt zählt mehr als jedes Material, Patt und die Remisregeln zählen 0. **Alpha-Beta** bricht
Äste ab, die das Ergebnis nicht mehr ändern. Einzelheiten im Expander „📐 Mathematische Formulierung“ der App.

## Methodik

- **Rechenkern** `schachkern` in Rust, derselbe wie in den anderen Stücken der Reihe. Für diese Demo ohne jede Zugsortierung, Tabelle oder
  Ruhesuche; nur schrittweises Vertiefen (der beste Zug der Tiefe davor wird zuerst angesehen).
- **Jeder erste Zug einzeln:** Die App bewertet jeden Zug der Stellung mit vollem Fenster, damit sichtbar wird, wie viele gleich gut sind.
- **Zweiter Rechenweg** in Python (`tests/schach_ref.py`): volles Minimax und ein Mattlöser, nur für die Tests.

## Befunde (gemessen, keine Behauptungen)

**Wie oft weiß die Materialsuche, was sie will?** 200 Stellungen nach je sechs zufälligen Halbzügen, ungefähr ausgeglichen
(`messung/eroeffnungen_200.txt`):

| Tiefe | gleich gute Züge (Median) | alle Züge gleich | genau ein bester Zug | Zug wechselt gegenüber Tiefe davor |
|---|---|---|---|---|
| 1 | 20 | 111 | 71 | – |
| 2 | 18 | 9 | 38 | 85 |
| 3 | 3,5 | 2 | 46 | 122 |
| 4 | 5 | 8 | 48 | 80 |

Die Zahl der gleich guten Züge sinkt nicht gleichmäßig mit der Tiefe (3,5 bei Tiefe 3, 5 bei Tiefe 4). Woran das liegt, ist hier nicht untersucht.

**Was spart das Abschneiden?** Knoten, zusammengezählt über zwölf feste Stellungen (vier bekannte Teststellungen und acht zufällig erspielte), jeweils
mit allen flacheren Tiefen davor:

| Tiefe | Alpha-Beta | volles Minimax |
|---|---|---|
| 1 | 344 | 344 |
| 2 | 2.164 | 11.586 |
| 3 | 32.878 | 389.008 |
| 4 | 196.189 | 14.347.348 |
| 5 | 5.863.743 | – |

Bei Tiefe 4 braucht Alpha-Beta 1/73 der Knoten von vollem Minimax. Volles Minimax ist bis Tiefe 4 gerechnet.

Beide Messreihen erzeugt `python tools/messen.py`; `tests/test_claims.py` rechnet sie neu und vergleicht mit den gespeicherten Dateien.

## Ehrliche Grenzen

- **Rand der Tiefe:** Die Suche zählt am Ende der Tiefe, auch mitten in einem Abtausch. Das Stück „Ruhesuche“ rechnet Schlagfolgen zu Ende;
  stille Drohungen hinter dem Rand bleiben auch dort.
- **Kein Plan:** In ruhigen Stellungen entscheidet bei gleichem Wert die Reihenfolge der Züge.
- **Matt** erkennt die Suche erst, wenn sie einen Halbzug über das Matt hinaus sieht.
- Die 200 Stellungen stammen aus zufälligen Eröffnungen, nicht aus Partien starker Spieler; die Zahlen gelten für diese Auswahl.
- Über die Spielstärke sagt diese Demo nichts.

## Verifikation

- **Orakel:** Die Werte aller ersten Züge aus dem Rechenkern stimmen mit vollem Minimax in Python überein: an allen Stellungen der App bis Tiefe 2, an
  ausgewählten bei Tiefe 3 und 4 und an zufällig erspielten Stellungen (`tests/test_oracle_materialsuche_schach.py`).
- **Matt:** an den beiden Matt-Stellungen dieselben mattsetzenden Züge wie ein unabhängiger Mattlöser.
- **Minimax gegen Alpha-Beta:** gleicher Zug und Wert im Rechenkern, mit weniger oder gleich vielen Knoten.
- **Oberfläche:** AppTest für jede Stellung, jedes Preset, jeden Knopf, Spielen bis zum Matt und den Permalink.

## Quellen

- C. Shannon, *Programming a Computer for Playing Chess*, Philosophical Magazine 41 (1950): Minimax mit einer Bewertung aus Material (Dame 9, Turm 5,
  Läufer und Springer 3, Bauer 1), Bauernstruktur und Beweglichkeit.
- [Stockfish, evaluate.cpp](https://github.com/official-stockfish/Stockfish/blob/bdd7e18ed883af61cb429931b0ee4e4a908ec05c/src/evaluate.cpp): bewertet
  mit neuronalen Netzen und skaliert deren Ausgabe auch nach dem Material.
- [Stockfish, movepick.cpp](https://github.com/official-stockfish/Stockfish/blob/bdd7e18ed883af61cb429931b0ee4e4a908ec05c/src/movepick.cpp):
  Sortierung der Züge, mit festen Figurenwerten.
- [Stockfish, search.cpp](https://github.com/official-stockfish/Stockfish/blob/bdd7e18ed883af61cb429931b0ee4e4a908ec05c/src/search.cpp):
  Beschneiden, auch mit festen Figurenwerten.
- Schachfiguren: Satz „cburnett“ von Colin M.L. Burnett, der Standard auf Lichess, genutzt unter BSD-Lizenz
  ([figuren/LICENSE.txt](figuren/LICENSE.txt)).

## Dateistruktur

| Datei | Zweck |
|---|---|
| `app.py` | Streamlit-App |
| `msu_algorithm.py` | Anbindung an den Rechenkern |
| `msu_constants.py` | Stellungen, Regler, Presets |
| `msu_evaluation.py` | Verdikte, Messreihen lesen |
| `msu_presets.py`, `msu_layout.py`, `msu_visualization.py` | Permalink und Presets, fester Kopf, Diagramme |
| `schach_brett.py`, `schach_pdf.py`, `schach_wert.py` | Brett, Zugschreibweise, PDF, Werte als Text |
| `tools/messen.py`, `messung/` | Messreihen und ihre Ergebnisse |
| `figuren/` | die zwölf Figuren als SVG, mit Lizenz |
| `modul_frisch.py` | lädt geänderte Hilfsmodule in der Cloud neu |
| `tests/` | Tests, darin `schach_ref.py` als zweiter Rechenweg |

## Bewusst nicht umgesetzt

Eigene Stellungen als FEN eingeben, Zugsortierung, Tabelle und alle weiteren Techniken (andere Stücke der Reihe).

## Lokal ausführen

Der Rechenkern kommt unter Linux (x86_64) als fertiges Wheel aus `requirements.txt`. Unter Windows und macOS vorher aus den Quellen des Kerns bauen
(Rust und maturin nötig).

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Tests ausführen

```bash
pip install -r requirements-dev.txt
pytest tests/ -v
```

Gebaut mit Streamlit, Plotly und Rust.

---

Diese Demo ist Teil des Portfolios von [Sebastian Hanisch](https://sebastianhanisch.net) – Operations Research und Machine Learning ([Über mich](https://sebastianhanisch.net/ueber-mich.html)). Mehr zu den Demos: [Interaktive Demos](https://sebastianhanisch.net/demos.html).
