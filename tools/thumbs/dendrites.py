"""arXiv 2612.30184, Fig. 1A and 1B condensed: a chain of modules that all receive the input and the label, and one neuron enlarged."""
import numpy as np

from style import Thumb, arc, bezier, mix, rounded

Y, R, REACH = 122, 20.5, 12.5                    # height of the chain, module radius, length of the arrows into modules and soma
MODULES = ((46.5, 20), (108, 90), (170, 130))    # center and rotation; the last rotation brings its first neuron to the lower right
ANGLE = (180, 140, 100, 58, 15, 330, 285, 235)   # the eight neurons of a module
RADIUS = (.69, .56, .73, .64, .73, .58, .73, .62)
LINKS = ((1, 4, 10), (1, 7, -15), (2, 5, 0), (2, 6, 12), (3, 8, -10), (3, 6, 0), (4, 7, 8), (5, 8, 0), (2, 3, 0), (6, 7, -20))    # from, to, bend in degrees


def polar(angle):
    return np.array([np.cos(np.radians(angle)), np.sin(np.radians(angle))])


def draw():
    t = Thumb()
    chain(t)
    enlarged = np.array([MODULES[-1][0], Y]) + RADIUS[0]*R*polar(ANGLE[0]+MODULES[-1][1])
    t.unit(*enlarged, 3.2, "main", w="thin", z=6)
    neuron(t, enlarged)
    return t


def chain(t):
    for x, rotation in MODULES:
        t.group(x, Y, 2*R, 2*R)
        neurons = [np.array([x, Y]) + r*R*polar(a+rotation) for a, r in zip(ANGLE, RADIUS)]
        for i, j, bend in LINKS:
            t.line(arc(neurons[i-1], neurons[j-1], -np.tan(np.radians(bend))/2), "muted", "hair", z=2)
        for q in neurons:
            t.unit(*q, 3.2, w="thin")
    for a, b in ((68.2, 86.5), (129.8, 148.1)):
        t.arrow([(a, Y), (b, Y)])
    first, second, third = (x for x, _ in MODULES)
    # The label comes from the right and the input from the left, on two lines at the same distance from the chain.
    rail(t, "accent2", 155.5, 184.4, first, (second, third), -REACH, 189.2, (0, 0, 1, 0), (201.6, 144.1, "Label"))
    rail(t, "accent1", 88, 35.6, third, (first, second), REACH, 6, (.15, .6, .35, .85), (18.4, 98.6, "Input"))


def rail(t, color, y, start, last, others, reach, dots, levels, word):
    t.arrow(rounded([(start, y), (last, y), (last, y+reach)], 4), color)
    for x in others:
        t.arrow([(x, y), (x, y+reach)], color)
    for i, level in enumerate(levels):
        t.unit(dots+8.25*i, y, 3.3, mix(t.c(color), level), color, w="thin")
    t.text(*word, color)


def neuron(t, enlarged):
    """One neuron with three dendritic branches, the middle one silent, in a card linked to its place in the chain."""
    edge = mix(t.c("main"), .6)
    t.box(4.8, 4.4, 210.5, 75.2, "main.back", edge, "thin", r=6.6, z=1)
    beam = [(176, 79.1), enlarged-(3.2, 0), enlarged+(3.2, 0), (204.6, 79.1)]
    t.gradient(beam, mix(t.c("main"), .7), "main.back")
    t.line([beam[1]+(0, .4), beam[0]], edge, "thin", z=2, cap="butt")
    t.line([beam[2]+(0, .4), beam[3]], edge, "thin", z=2, cap="butt")

    y, step, (sx, r) = 42, 23.5, (159.5, 18.3)
    sources = {1: (22, y+step), 2: (22, y), 3: (22, y-step)}
    for i, end in ((1, y+step), (2, y+step-4), (2, y+2), (3, y-2.75), (2, y-step+4), (3, y-step)):      # each branch sees two sources
        t.line([sources[i], (71.5, end)], w="hair")
    for q in sources.values():
        t.unit(*q, 7.3)
    for by, angle, color, sign in ((y+step, 150, "ink", 1), (y, 180, "inactive", 1), (y-step, 210, "ink", -1)):
        a, b = np.array([97.2, by]), np.array([sx, y]) + r*polar(angle)
        h = .3915*np.hypot(*(b-a))
        t.line(bezier([a, a+(h, 0), b+h*polar(angle), b]), color, "strong", z=4)
        t.box(71.5, by-9.2, 25.7, 18.3, "paper", color, r=2.6, z=5)
        t.line([(75.2, by-4.4*sign), (84.3, by-4.4*sign), (93.5, by+5.9*sign)], color, z=6)
    t.unit(sx, y, r, "main", w="strong", z=6)
    t.text(sx, y, "$f_i$", t.on("main"), 14.5)
    soma = np.array([sx, y])
    t.arrow(bezier([soma+r*polar(-20), (204.6, y-11), (204.6, y+25.7), soma+r*polar(35)]))               # the persistent self-coupling
    t.arrow([(sx, y+r+1.5+REACH), (sx, y+r+1.5)], "accent2")
    t.arrow([(sx, y-r-1.5-REACH), (sx, y-r-1.5)], "accent1")
