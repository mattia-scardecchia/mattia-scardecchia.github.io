"""arXiv 2509.05041, Fig. 1 simplified to two layers of six units: the input feeds layer 1, the couplings lambda tie corresponding
units of the layers, and the output reads layer L and is fed back to it."""
from style import Thumb, arc

R = 4.7                                                     # unit radius
LAYERS = {"1": 76, "L": 142}                                # centers
Y, WIDTH, HEIGHT = 74.8, 48.4, 114.4                        # of the ellipse behind a layer
UNIT_Y = (39.6, 26.4, 6.6, -9.9, -27.5, -42.9)              # shared by the layers, so corresponding units sit level
UNIT_X = {"1": (-10.5, 9.9, -8.8, 11, -9.3, 7.2), "L": (8.8, -11, 11.5, -6.6, 10.5, -9.3)}
LINKS = {"1": ((0, 1, .25), (1, 2, .25), (2, 4, .25), (3, 1, .25), (4, 5, .25), (5, 3, .25), (2, 3, .25)),       # from, to, bend
         "L": ((1, 0, -.3), (0, 2, .35), (2, 5, -.2), (3, 1, -.3), (5, 4, .3), (4, 1, .15), (0, 3, -.25))}
INPUT, OUTPUT = (23, (115.5, 91.8, 68.2, 25.8)), (193.6, (101.2, 48.4))     # column and heights; dots between the last two
Y_WORDS = 150.7


def draw():
    t = Thumb()
    units = {k: [(x+dx, Y+dy) for dx, dy in zip(UNIT_X[k], UNIT_Y)] for k, x in LAYERS.items()}
    for k, x in LAYERS.items():
        t.group(x, Y, WIDTH, HEIGHT)
        t.text(x, Y_WORDS, f"Layer ${k}$")
        for i, j, bend in LINKS[k]:
            t.line(arc(units[k][i], units[k][j], bend), "muted", "hair")
        for ux, uy in units[k]:
            t.unit(ux, uy, R, "quiet.area")
            t.arrow(arc((ux-R*.98, uy+R*.25), (ux-R*.15, uy+R*1.08), -1.6), w="thin", z=6, head=.55)
    a, b = LAYERS["1"]+WIDTH/2, LAYERS["L"]-WIDTH/2
    for (x1, y), (x2, _) in zip(units["1"], units["L"]):
        t.line([(x1, y), (a, y)], "main", z=2)
        t.line([(a, y), (b, y)], "main", z=2, dash=(2.4, 1.9))          # dashed: the layers left out
        t.line([(b, y), (x2, y)], "main", z=2)
    t.text(sum(LAYERS.values())/2, 9.4, r"$\lambda$", "main", 15)

    for (x, heights), color, word, side in ((INPUT, "accent1", "Input", -1), (OUTPUT, "accent2", "Output", 1)):
        t.text(x, Y_WORDS, word, color)
        for y in heights:
            t.arrow([(3.3 if side < 0 else 216.7, y), (x+side*(R+.5), y)], color)
            t.unit(x, y, R, color)
        for f in (.25, .5, .75):
            t.unit(x, heights[-2]+f*(heights[-1]-heights[-2]), 1.2, "ink", None)
    for y in INPUT[1]:
        for q in units["1"][1:5]:
            t.line([(INPUT[0], y), q], "accent1", "hair", z=2)
    for y in OUTPUT[1]:
        for n, q in enumerate(units["L"]):
            t.line([(OUTPUT[0], y), q], "muted" if n % 2 else "accent2", "hair", z=2)
    return t
