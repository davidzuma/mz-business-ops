#!/usr/bin/env python3
"""Build MZtech tote-bag design for a 200 x 80 mm print area.

Canvas: 2362 x 945 px = 200 x 80 mm at 300 dpi. Transparent background only:
transparent pixels receive no ink, so no border or box prints on the fabric.
Content: the horizontal lockup (trust-check mark + MZtech wordmark), scaled
to ~95% of the print width and centered.

Outputs SVG master and 300 dpi PNG into this folder.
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
W, H = 2362, 945  # 200 x 80 mm at 300 dpi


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


def mark(pillar: str, check: str = "url(#check)"):
    return (
        '<g fill="none" stroke-width="15" stroke-linecap="round" stroke-linejoin="round">'
        f'<path d="M24 96V30" stroke="{pillar}"/>'
        f'<path d="M96 96V22" stroke="{pillar}"/>'
        f'<path d="M24 30L56 66L96 22" stroke="{check}"/></g>'
    )


# Lockup internal coordinates, identical to assets/brand/logo/lockup.svg
LW, LH = 465, 168
MAIN, MAIN_W = outline("MZtech", 68, "url(#wm)")
DOT_R = 0.0823 * 68
DOT_X = 178 + MAIN_W + 0.06 * 68

k = (W * 0.95) / LW  # ~95% of print width
tx = (W - LW * k) / 2
ty = (H - LH * k) / 2

svg = (
    f'<svg xmlns="http://www.w3.org/2000/svg" width="200mm" height="80mm" '
    f'viewBox="0 0 {W} {H}" role="img" aria-labelledby="t d">'
    f'<title id="t">MZtech tote bag print, 200 x 80 mm</title>'
    f'<desc id="d">Transparent tote-bag artwork: the MZtech lockup (trust-check '
    f'mark with MZtech wordmark and cyan dot), no background so no border prints.</desc>'
    f"<defs>"
    f'<linearGradient id="check" gradientUnits="userSpaceOnUse" x1="24" y1="0" x2="96" y2="0">'
    f'<stop offset="0" stop-color="{CYAN}"/><stop offset="1" stop-color="{SKY}"/></linearGradient>'
    f'<linearGradient id="pillar" gradientUnits="userSpaceOnUse" x1="0" y1="22" x2="0" y2="96">'
    f'<stop offset="0" stop-color="{NAVY}"/><stop offset="1" stop-color="{BLUE}"/></linearGradient>'
    f'<linearGradient id="wm" x1="0" y1="0" x2="1" y2="0">'
    f'<stop offset="0" stop-color="{NAVY}"/><stop offset="1" stop-color="{BLUE}"/></linearGradient>'
    f'<linearGradient id="accent" x1="0" y1="0" x2="1" y2="0">'
    f'<stop offset="0" stop-color="{CYAN}"/><stop offset="1" stop-color="{SKY}"/></linearGradient>'
    f"</defs>"
    f'<g transform="translate({tx:.1f},{ty:.1f}) scale({k:.4f})">'
    f'<g transform="translate(24,24)">{mark("url(#pillar)")}</g>'
    f'<g transform="translate(178,116)">{MAIN}</g>'
    f'<circle cx="{DOT_X:.2f}" cy="{116 - DOT_R:.2f}" r="{DOT_R:.2f}" fill="url(#accent)"/>'
    f"</g></svg>"
)

(HERE / "bag-lockup-200x80.svg").write_text(svg)
png = HERE / "bag-lockup-200x80.png"
# Render at 600 dpi (4724 x 1890 px): the shop warns below ~300 dpi effective,
# so double resolution leaves headroom if the design is enlarged in the editor.
subprocess.run(
    ["rsvg-convert", "--format=png", f"--width={W * 2}", f"--height={H * 2}",
     f"--output={png}", str(HERE / "bag-lockup-200x80.svg")],
    check=True,
)
Image.open(png).convert("RGBA").save(png, dpi=(600, 600))
print(f"built bag-lockup-200x80.svg/.png ({W * 2}x{H * 2}, 600 dpi, transparent)")
