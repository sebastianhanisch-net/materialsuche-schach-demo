"""Stellungen, Regler-Grenzen und Presets der Demo „Materialsuche“."""

START = "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1"
EINSTELLUNG = "eval=mat"          # reine Materialsuche: Alpha-Beta, sonst nichts
MINIMAX = "minimax,eval=mat"      # volles Minimax zum Vergleich

# Schlüssel -> (Anzeigename, FEN)
STELLUNGEN = {
    "start": ("Startstellung", START),
    "gabel": ("Springergabel: Turm gewinnen", "r3k3/7p/8/3N4/8/8/P7/4K3 w - - 0 1"),
    "matt1": ("Matt in 1", "6k1/5ppp/8/8/8/8/8/R5K1 w - - 0 1"),
    "matt2": ("Matt in 2 mit zwei Türmen", "7k/8/8/8/8/8/R7/1R4K1 w - - 0 1"),
    "bauer": ("Gedeckter Bauer", "4k3/8/2p5/3p4/8/8/3Q4/4K3 w - - 0 1"),
    "kiwipete": ("Volles Mittelspiel („Kiwipete“)", "r3k2r/p1ppqpb1/bn2pnp1/3PN3/1p2P3/2N2Q1p/PPPBBPPP/R3K2R w KQkq - 0 1"),
    "endspiel": ("Turmendspiel mit Bauern", "8/2p5/3p4/KP5r/1R3p1k/8/4P1P1/8 w - - 0 1"),
    "mittelspiel": ("Ruhiges Mittelspiel", "r4rk1/1pp1qppp/p1np1n2/2b1p1B1/2B1P1b1/P1NP1N2/1PP1QPPP/R4RK1 w - - 0 10"),
}

# Zwölf feste Stellungen für die Knotenzählung: vier bekannte Teststellungen und acht zufällig erspielte Eröffnungen.
ZWOELF = (
    START,
    STELLUNGEN["kiwipete"][1],
    STELLUNGEN["endspiel"][1],
    STELLUNGEN["mittelspiel"][1],
    "rnb1kbn1/pp1ppppr/1q6/7p/2pNP2P/5P2/PPPP2P1/RNBQKB1R w KQq - 3 1",
    "rnbqkbnr/1pppp3/p4p2/5Ppp/2P5/1P6/P2PP1PP/RNBQKBNR w KQkq - 0 1",
    "rnbqkbn1/ppp1p1pr/3p1p2/1P5p/8/P1P2N2/3PPPPP/RNBQKB1R w KQq - 0 1",
    "rn1qkbnr/pb1pppp1/2p4p/7Q/1pP1P2P/N7/PP1P1PP1/R1B1KBNR w KQkq - 2 1",
    "1rbqkbnr/ppp3pp/2n5/3ppp2/7P/1P4P1/P1PPPP1R/RNBQKBN1 w Qk - 1 1",
    "rnb1kbnr/pppp1pp1/4p2p/8/1P1q4/P2P2PN/2P1PP1P/RNBQKB1R w KQkq - 1 1",
    "r1b1kb1r/pppp1pp1/2n4n/4p1qp/1P3N2/2P3P1/P2PPP1P/RNBQKB1R w KQkq - 1 1",
    "rnbqkbnr/1p3pp1/p1ppp2p/7P/6P1/1PP5/P2PPP2/RNBQKBNR w KQkq - 0 1",
)

TIEFE_MIN, TIEFE_MAX, TIEFE_STANDARD = 1, 5, 4
MINIMAX_BIS = 4        # tiefer wird das volle Minimax zu teuer für eine Seite, die sofort antworten soll

PRESETS = {
    "Startstellung (Voreinstellung)": {"stellung": "start", "tiefe": 4},
    "Gabel: erst ab Tiefe 3": {"stellung": "gabel", "tiefe": 3},
    "Matt in 1 übersehen": {"stellung": "matt1", "tiefe": 1},
    "Matt in 2 erst ab Tiefe 4": {"stellung": "matt2", "tiefe": 4},
    "Am Rand der Tiefe": {"stellung": "bauer", "tiefe": 1},
}
PRESET_HELP = {
    "Startstellung (Voreinstellung)": "Tiefe 4: alle 20 Züge sind gleich gut.",
    "Gabel: erst ab Tiefe 3": "Der Springer greift König und Turm an. Bei Tiefe 2 sieht die Engine den Turmgewinn noch nicht.",
    "Matt in 1 übersehen": "Bei Tiefe 1 zählt die Engine nur Material und bemerkt das Matt nicht.",
    "Matt in 2 erst ab Tiefe 4": "Zwei Türme setzen den König am Rand in zwei Zügen matt.",
    "Am Rand der Tiefe": "Die Dame schlägt einen gedeckten Bauern, weil der Rückschlag hinter dem Rand liegt.",
}
