"""Build the drawn thumbnails of the publication list: images/pub-<name>.svg from <name>.py, for all or for the names given.

    python3 tools/thumbs/build.py [dendrites ...]          (needs matplotlib; the published files were built with 3.10.8)

A new thumbnail is one file here with a function draw() that returns a Thumb (style.py), and its name in NAMES. Look at
the result in the page, light and dark, at its real size. Photos are free: they are not built here.
"""
import importlib
import sys
from pathlib import Path

from palette import colors, contrast
from style import NEUTRAL

NAMES = ("dendrites", "predictable_latents", "darnn")
IMAGES = Path(__file__).resolve().parents[2]/"images"

for name, color in colors().items():
    ratio = contrast(color, NEUTRAL["background"])
    if "." not in name and ratio < 4:
        print(f"warning: {name} {color} is hard to read on the background (contrast {ratio:.1f}, want 4 or more)")
for name in sys.argv[1:] or NAMES:
    out = IMAGES/f"pub-{name.replace('_', '-')}.svg"
    importlib.import_module(name).draw().save(out)
    print(out.relative_to(IMAGES.parent))
