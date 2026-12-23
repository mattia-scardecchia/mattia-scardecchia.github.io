"""The palette of the drawn thumbnails. To change it, add an entry to PALETTES, name it in ACTIVE and run build.py;
then set --text in style.css to the new `ink`, which is also the color of the page's text in light mode.

A palette has one dark `ink` (outlines, plain arrows, text) and five families, named by use and not by hue, so that the
drawings do not change with it. A family has three steps:

    main        strong   lines and words; must be readable on the grey background (build.py warns if it is not)
    main.area   medium   filled shapes
    main.back   pale     backgrounds and boxes

A family can also be given as its strong color alone: the other two steps are then mixed from it.

Habits, not rules: `main` is what the paper is about, `quiet` what supports it; the accents come in order, only when the
drawing needs more colors. In the diagrams so far the input is accent1 and the output accent2.
"""
from matplotlib.colors import to_hex, to_rgb

ACTIVE = "aqua splash"

PALETTES = {
    # Pantone's color of the year 2027 (14-4812, the medium accent1), with colors of its set "A Place in Space":
    # Galaxy Blue, Virtual Pink, Cosmic Sky. Screen values are approximate. Pantone's set has no warm color: accent3 is ours.
    "aqua splash": {
        "ink": "#011C44",
        "main": ("#2A4C7D", "#8FA5C8", "#E3E6ED"),
        "quiet": ("#6C6C9C", "#AAAAC4", "#E2E2EC"),
        "accent1": ("#0B7278", "#85CED1", "#DDF1F2"),
        "accent2": ("#C6174E", "#E79AB2", "#F8E3EA"),
        "accent3": ("#8C6414", "#E6BE6E", "#F7EEDB"),
    },
}


def mix(color, share, base="#FFFFFF"):
    """`share` of a color over a base color."""
    return to_hex([share*c + (1-share)*b for c, b in zip(to_rgb(color), to_rgb(base))])


def contrast(a, b):
    """WCAG contrast ratio of two colors, from 1 to 21."""
    def luminance(color):
        return sum(k*(c/12.92 if c <= .04045 else ((c+.055)/1.055)**2.4) for k, c in zip((.2126, .7152, .0722), to_rgb(color)))
    hi, lo = sorted((luminance(a), luminance(b)), reverse=True)
    return (hi+.05)/(lo+.05)


def colors(name=None):
    """The palette as a flat dictionary: "ink", "main", "main.area", "main.back", "quiet", ..."""
    flat = {}
    for family, value in PALETTES[name or ACTIVE].items():
        if family == "ink":
            flat["ink"] = value
            continue
        strong, area, back = (value, mix(value, .5), mix(value, .13)) if isinstance(value, str) else value
        flat.update({family: strong, f"{family}.area": area, f"{family}.back": back})
    return flat
