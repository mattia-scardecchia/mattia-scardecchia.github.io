"""The look shared by the drawn thumbnails: one canvas, font, set of line widths and arrowhead, with the colors of palette.py.

The canvas is 220 x 165 units and one unit is one pixel of the page at its 100% size, so every length, line width and
font size below is the smallest a reader sees on a desktop; style.css enlarges the page with the window. Drawings name colors ("ink", "main", "accent1.area"). To deviate, a drawing
passes a hex color, a width or a size of its own. The content of a drawing depends on its paper and is not standardized.
"""
import matplotlib as mpl
mpl.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import to_rgb
from matplotlib.patches import Circle, Ellipse, FancyBboxPatch, PathPatch, Polygon, Rectangle
from matplotlib.path import Path

from palette import colors, contrast, mix

W, H = 220, 165
# Text becomes outlines. The fixed salt and date make a rebuild byte-identical.
RC = {"font.family": "STIXGeneral", "mathtext.fontset": "stix", "svg.fonttype": "path", "svg.hashsalt": "thumbs"}
TEXT = {"word": 12, "small": 10.5, "symbol": 13}
LINE = {"hair": .7, "thin": .8, "outline": 1.0, "line": 1.3, "strong": 1.5}
HEAD_LENGTH, HEAD_WIDTH, HEAD_NOTCH = 6.2, 5.5, .30        # the notch is a fraction of the length
NEUTRAL = {"background": "#F1F2F4", "paper": "#FFFFFF", "muted": "#8A94A0", "inactive": "#B0B5BB"}


def bezier(points, n=40):
    """A quadratic (3 points) or cubic (4 points) curve."""
    t, p = np.linspace(0, 1, n)[:, None], np.asarray(points, float)
    if len(p) == 3:
        return (1-t)**2*p[0] + 2*t*(1-t)*p[1] + t**2*p[2]
    return (1-t)**3*p[0] + 3*t*(1-t)**2*p[1] + 3*t**2*(1-t)*p[2] + t**3*p[3]


def arc(p, q, bend=0.):
    """A curve from p to q; bend > 0 bends to the right of the direction of travel."""
    p, q = np.asarray(p, float), np.asarray(q, float)
    d = q - p
    return bezier([p, (p+q)/2 + bend*np.array([d[1], -d[0]]), q]) if bend else np.array([p, q])


def rounded(points, radius):
    """A polyline with rounded corners."""
    pts = [np.asarray(p, float) for p in points]
    out = [pts[0]]
    for a, b, c in zip(pts, pts[1:], pts[2:]):
        u, v = (a-b)/np.hypot(*(a-b)), (c-b)/np.hypot(*(c-b))
        out += list(bezier([b+radius*u, b, b+radius*v], 12))
    return np.array(out + [pts[-1]])


class Thumb:
    def __init__(self):
        mpl.rcParams.update({**RC, "font.size": TEXT["word"]})
        self.colors = {**NEUTRAL, **colors()}
        self.fig = plt.figure(figsize=(W/72, H/72))
        self.ax = self.fig.add_axes([0, 0, 1, 1])
        self.ax.axis("off")
        self._limits()
        self.ax.add_patch(Rectangle((-1, -1), W+2, H+2, color=self.c("background"), zorder=-10))

    def _limits(self):
        self.ax.set_xlim(0, W)
        self.ax.set_ylim(0, H)

    def c(self, name):
        """The color of a name; a hex color is returned as it is."""
        return self.colors.get(name, name)

    def on(self, name):
        """The more readable of paper and ink on a filled shape of this color."""
        return max(("paper", "ink"), key=lambda text: contrast(self.c(text), self.c(name)))

    def line(self, points, color="ink", w="line", z=3, dash=None, cap="round"):
        x, y = np.asarray(points, float).T
        style = {"ls": (0, dash), "dash_capstyle": "butt"} if dash else {}
        self.ax.plot(x, y, color=self.c(color), lw=LINE.get(w, w), zorder=z, solid_capstyle=cap, solid_joinstyle="round", **style)

    def arrow(self, points, color="ink", w="line", z=4, head=1.):
        """A line that ends in the shared arrowhead, whose tip is the last point; `head` scales the arrowhead."""
        pts, length, width = np.asarray(points, float), head*HEAD_LENGTH, head*HEAD_WIDTH
        s = np.r_[0, np.cumsum(np.hypot(*np.diff(pts, axis=0).T))]
        stop = s[-1] - length*(1-HEAD_NOTCH)

        def at(d):
            return np.array([np.interp(d, s, pts[:, i]) for i in (0, 1)])
        tip, back = pts[-1], at(max(s[-1]-length, 0))
        u = (tip-back)/np.hypot(*(tip-back))
        v = np.array([-u[1], u[0]])
        self.line(np.vstack([pts[s < stop], at(stop)]), color, w, z, cap="butt")
        self.ax.add_patch(Polygon([tip, tip-length*u+width/2*v, tip-length*(1-HEAD_NOTCH)*u, tip-length*u-width/2*v],
                                  closed=True, fc=self.c(color), ec=self.c(color), lw=.5, joinstyle="round", zorder=z))

    def unit(self, x, y, r, fill="paper", edge="ink", w="outline", z=5):
        """A circle: a neuron, a node, a dot (edge=None)."""
        self.ax.add_patch(Circle((x, y), r, fc=self.c(fill), ec=self.c(edge) if edge else "none", lw=LINE.get(w, w), zorder=z))

    def group(self, x, y, w, h, fill="quiet.back", z=1):
        """A pale ellipse behind the units of a layer or module."""
        self.ax.add_patch(Ellipse((x, y), w, h, fc=self.c(fill), ec=mix(self.c("muted"), .45, self.c(fill)), lw=.5, zorder=z))

    def box(self, x, y, w, h, fill="paper", edge="ink", lw="outline", r=2.5, z=3):
        self.ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle=f"round,pad=0,rounding_size={r}", fc=self.c(fill), ec=self.c(edge),
                                         lw=LINE.get(lw, lw), zorder=z))

    def polygon(self, points, fill="paper", edge="ink", lw="outline", z=3):
        self.ax.add_patch(Polygon(points, closed=True, fc=self.c(fill), ec=self.c(edge) if edge else "none", lw=LINE.get(lw, lw),
                                  joinstyle="round", zorder=z))

    def text(self, x, y, s, color="ink", size="word", ha="center", va="center", z=7):
        self.ax.text(x, y, s, color=self.c(color), fontsize=TEXT.get(size, size), ha=ha, va=va, zorder=z)

    def gradient(self, points, top, bottom, z=2):
        """A polygon that fades from one color to another."""
        p, t = np.asarray(points, float), np.linspace(0, 1, 96)[:, None]
        (x0, y0), (x1, y1) = p.min(0), p.max(0)
        ramp = (1-t)*np.array(to_rgb(self.c(top))) + t*np.array(to_rgb(self.c(bottom)))
        image = self.ax.imshow(ramp[:, None], extent=(x0, x1, y0, y1), aspect="auto", interpolation="none", zorder=z)
        image.set_clip_path(PathPatch(Path(p), transform=self.ax.transData))
        self._limits()

    def image(self, x, y, size, file, z=3):
        self.ax.imshow(plt.imread(file), extent=(x, x+size, y, y+size), interpolation="none", zorder=z)
        self.ax.add_patch(Rectangle((x, y), size, size, fc="none", ec=self.c("ink"), lw=LINE["outline"], zorder=z+1))
        self._limits()

    def matrix(self, x, y, size, values, color="quiet", z=3):
        """A square of cells, each a share (0 to 1) of the color over white."""
        n = len(values)
        for i, row in enumerate(values):
            for j, share in enumerate(row):
                self.ax.add_patch(Rectangle((x+j*size/n, y+i*size/n), size/n, size/n, fc=mix(self.c(color), share), ec="white", lw=.35, zorder=z))
        self.ax.add_patch(Rectangle((x, y), size, size, fc="none", ec=self.c("ink"), lw=LINE["outline"], zorder=z+1))

    def save(self, path, **options):
        self.fig.savefig(path, **({"metadata": {"Date": None}} if str(path).endswith(".svg") else {}), **options)
        plt.close(self.fig)
