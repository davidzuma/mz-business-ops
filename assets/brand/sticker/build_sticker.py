#!/usr/bin/env python3
"""Build MZtech 54 x 54 mm square sticker designs.

Canvas: 1276 x 1276 px = 54 x 54 mm at 600 dpi (2x the shop's recommended
638 px, for resolution headroom). Stickers are cut square to the edge, so
designs are full-bleed:

- sticker-mark: navy->blue gradient tile with the white trust-check mark
  (the avatar design, square corners for the square cut),
- sticker-lockup: white-vinyl alternative, transparent background with the
  horizontal lockup (mark + MZtech + cyan dot) centered.

Outputs SVG masters and 600 dpi PNGs into this folder.
"""
import subprocess
from pathlib import Path

from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
FONT = ROOT / "templates/proposal/fonts/Poppins-600.woff2"

NAVY, BLUE, CYAN, SKY = "#282769", "#1a407e", "#178dc2", "#16add8"
S = 1276  # 54 mm at 600 dpi


def mark(pillar: str, check: str = "url(#check)"):
    return (
        '<g fill="none" stroke-width="15" stroke-linecap="round" stroke-linejoin="round">'
        f'<path d="M24 96V30" stroke="{pillar}"/>'
        f'<path d="M96 96V22" stroke="{pillar}"/>'
        f'<path d="M24 30L56 66L96 22" stroke="{check}"/></g>'
    )


def outline(text: str, size: float, color, tf: float = -0.02):
    font = TTFont(FONT)
    gs = font.getGlyphSet()
    cmap = font.getBestCmap()
    hmtx = font["hmtx"]
    s = size / font["head"].unitsPerEm
    x = 0.0
    parts = []
    for i, ch in enumerate(text):
        pen = SVGPathPen(gs)
        gs[cmap[ord(ch)]].draw(pen)
        c = color[i] if isinstance(color, list) else color
        parts.append(
            f'<path transform="translate({x:.2f},0) scale({s:.6f},{-s:.6f})" '
            f'd="{pen.getCommands()}" fill="{c}"/>'
        )
        x += hmtx[cmap[ord(ch)]][0] * s + tf * size
    return "".join(parts), x - tf * size


DEFS = (
    '<linearGradient id="check" gradientUnits="userSpaceOnUse" x1="24" y1="0" x2="96" y2="0">'
    f'<stop offset="0" stop-color="{CYAN}"/><stop offset="1" stop-color="{SKY}"/></linearGradient>'
    '<linearGradient id="pillar" gradientUnits="userSpaceOnUse" x1="0" y1="22" x2="0" y2="96">'
    f'<stop offset="0" stop-color="{NAVY}"/><stop offset="1" stop-color="{BLUE}"/></linearGradient>'
    '<linearGradient id="tile" x1="0" y1="0" x2="1" y2="1">'
    f'<stop offset="0" stop-color="{NAVY}"/><stop offset="1" stop-color="{BLUE}"/></linearGradient>'
    '<linearGradient id="dotg" x1="0" y1="0" x2="1" y2="0">'
    f'<stop offset="0" stop-color="{CYAN}"/><stop offset="1" stop-color="{SKY}"/></linearGradient>'
)


def save(name: str, svg: str):
    (HERE / f"{name}.svg").write_text(svg)
    png = HERE / f"{name}.png"
    subprocess.run(
        ["rsvg-convert", "--format=png", f"--width={S}", f"--height={S}",
         f"--output={png}", str(HERE / f"{name}.svg")],
        check=True,
    )
    Image.open(png).convert("RGBA").save(png, dpi=(600, 600))
    print(f"built {name}.svg/.png ({S}x{S}, 600 dpi)")


def build_mark():
    """Full-bleed gradient tile with the white mark (square corners)."""
    scale = 4.466  # same proportions as the 800px avatar
    off_x = (S - 164 * scale) / 2
    off_y = (S - 120 * scale) / 2
    body = (
        f'<rect width="{S}" height="{S}" fill="url(#tile)"/>'
        f'<g transform="translate({off_x:.1f},{off_y:.1f}) scale({scale:.3f})">{mark(WHITE := "#ffffff")}</g>'
    )
    save("sticker-mark-54x54", svg_doc(body, DEFS))


def build_lockup():
    """White-vinyl alternative: transparent bg + horizontal lockup centered."""
    main, main_w = outline("MZtech", 68, "url(#wm)")
    dot_r = 0.0823 * 68
    dot_x = 178 + main_w + 0.06 * 68
    lw, lh = 465, 168
    k = S * 0.86 / lw
    tx, ty = (S - lw * k) / 2, (S - lh * k) / 2
    body = (
        f'<g transform="translate({tx:.1f},{ty:.1f}) scale({k:.4f})">'
        f'<g transform="translate(24,24)">{mark("url(#pillar)")}</g>'
        f'<g transform="translate(178,116)">{main}</g>'
        f'<circle cx="{dot_x:.2f}" cy="{116 - dot_r:.2f}" r="{dot_r:.2f}" fill="url(#dotg)"/>'
        f"</g>"
    )
    extra = (
        '<linearGradient id="wm" x1="0" y1="0" x2="1" y2="0">'
        f'<stop offset="0" stop-color="{NAVY}"/><stop offset="1" stop-color="{BLUE}"/></linearGradient>'
    )
    save("sticker-lockup-54x54", svg_doc(body, DEFS + extra))


def svg_doc(body: str, defs: str):
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="54mm" height="54mm" '
        f'viewBox="0 0 {S} {S}" role="img" aria-labelledby="t d">'
        f'<title id="t">MZtech sticker, 54 x 54 mm</title>'
        f'<defs>{defs}</defs>{body}</svg>'
    )


if __name__ == "__main__":
    build_mark()
    build_lockup()
