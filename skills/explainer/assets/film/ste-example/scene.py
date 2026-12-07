"""Plain words for hard jobs: a 20 second STE explainer in the studio look (cards, arrows, a counter)."""
from engine import BigText, Card, Counter, Film, PenMark, Route

BLUE = (42, 93, 176)
RED = (200, 50, 43)
INK = (22, 27, 38)
CARD_W, CARD_H, GAP = 3200, 1800, 4400
XS = [i * GAP for i in range(4)]
MID = (XS[0] + XS[-1]) / 2


def build_film(doc):
    L, E, W = doc.L, doc.E, doc.W
    film = Film(doc.duration, fps=30, look="studio")

    # 1  the question
    film.add(BigText("NOBODY CAN MISREAD", MID, -2300, 700, L(1) - 0.1, rgb=INK, shadow=False, grunge=False, type_on=0.7))
    film.add(PenMark("underline", MID, -2080, 5600, 60, t_in=W(1, "misread") - 0.2, dur=0.5, width=34, rgb=RED))

    # 2-5  one card per rule, in the order the narrator says them
    steps = [("ASD-STE100", ["Simplified Technical English", "From aircraft maintenance"], 2),
             ("ONE WORD", ["One word, one meaning", "CLOSE is a verb. Never \"near\"."], 3),
             ("SHORT", ["An instruction: 20 words max", "A description: 25 words max"], 4),
             ("COMMAND", ["Close the valve.", "Not: the valve must be closed."], 5)]
    for (title, lines, line), x in zip(steps, XS):
        film.add(Card(x, 0, CARD_W, CARD_H, L(line) + 0.05, title=title, lines=lines, accent=BLUE, title_size=280, body_size=140))
    for a, b, line in zip(XS, XS[1:], (3, 4, 5)):
        film.add(Route((a + CARD_W / 2 + 80, 0), (b - CARD_W / 2 - 80, 0), t_in=L(line) - 0.2, dur=0.5, bend=-0.3, width=24, rgb=INK))
    film.add(Counter(XS[2], 2150, 600, 20, W(4, "twenty") - 0.1, dur=0.9, caption="WORDS MAX", rgb=RED))

    # camera: the question, along the row (landing just after each card appears), then the whole set
    film.shot(0.0, MID, -2250, 0.52)
    film.shot(E(1) + 0.3, MID, -1100, 0.34)
    for (title, lines, line), x in zip(steps, XS):
        film.shot(L(line) + 0.45, x, 350, 0.62, rot=-0.4 if line % 2 else 0.4)
        film.shot(E(line) - 0.1, x + 350, 500 if line != 4 else 600, 0.58)
    film.shot(L(6) + 0.6, MID, 0, 0.27)
    film.shot(film.duration, MID, -200, 0.205, radius=20000, strength=0.1)
    return film
