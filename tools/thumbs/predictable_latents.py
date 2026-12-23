"""arXiv 2610.34663, panel 1 of the setting figure: a temporal objective on the latents of two frames, and a decoder that also
receives the past frame. The two frames are from Bridge V2, at the size they are shown."""
from pathlib import Path

import numpy as np

from style import Thumb

ASSETS = Path(__file__).parent/"assets"
PAST, NEXT, RECONSTRUCTION = 36, 104, 188        # columns
FRAME, LATENT, CODER = 30, 17, 20                # sizes: frame, latent, height of encoder and decoder
Y_FRAME, Y_CODER, Y_LATENT, Y_OBJECTIVE = 30, 72, 104, 134


def draw():
    t = Thumb()
    for x, file, name, dx in ((PAST, "frame_t", "$x_t$", -7), (NEXT, "frame_t1", "$x_{t+1}$", 0), (RECONSTRUCTION, "frame_t1", r"$\hat{x}_{t+1}$", 0)):
        t.image(x-FRAME/2, Y_FRAME, FRAME, ASSETS/f"{file}.png")
        t.text(x+dx, Y_FRAME-9.5, name, size="symbol")
    for x, seed in ((PAST, 0), (NEXT, 1)):
        coder(t, x, "E")
        t.matrix(x-LATENT/2, Y_LATENT, LATENT, np.random.default_rng(seed).uniform(.25, 1, (6, 6)))
        for a, b in ((Y_FRAME+FRAME, Y_CODER), (Y_CODER+CODER, Y_LATENT), (Y_LATENT+LATENT, Y_OBJECTIVE)):
            t.arrow([(x, a+1.5), (x, b-1)])
    middle, y = (PAST+NEXT)/2, Y_LATENT+LATENT/2
    t.text(middle, y-1, "$a_t$", size="symbol")
    t.arrow([(middle, Y_LATENT+LATENT+1.5), (middle, Y_OBJECTIVE-1)])
    t.text(PAST-LATENT/2-4, y-1, "$z_t$", size="symbol", ha="right")
    t.text(NEXT+LATENT/2+4, y-1, "$z_{t+1}$", size="symbol", ha="left")
    t.box(PAST-18, Y_OBJECTIVE, NEXT-PAST+36, 20, "main.back", "main", r=3.5)
    t.text(middle, Y_OBJECTIVE+9.5, "temporal objective", "main")

    coder(t, RECONSTRUCTION, "D")
    t.arrow([(NEXT+LATENT/2+31, y), (RECONSTRUCTION, y), (RECONSTRUCTION, Y_CODER+CODER+1)])
    t.arrow([(RECONSTRUCTION, Y_CODER-1.5), (RECONSTRUCTION, Y_FRAME+FRAME+1)])
    a, b, y = PAST+7, RECONSTRUCTION-27, Y_CODER+CODER/2
    t.arrow([(a, Y_FRAME), (a, 7), (b, 7), (b, y), (RECONSTRUCTION-12, y)], "accent1")
    t.text(RECONSTRUCTION-13, Y_CODER+CODER-2.5, "past frame", "accent1", "small", ha="right")
    return t


def coder(t, x, letter):
    t.polygon([(x-15, Y_CODER), (x+15, Y_CODER), (x+7.5, Y_CODER+CODER), (x-7.5, Y_CODER+CODER)])
    t.text(x, Y_CODER+CODER/2-.3, letter)
