#!/usr/bin/env python3
"""Build MZtech 54 x 54 mm sticker designs.

Canvas: 1276 x 1276 px = 54 x 54 mm at 600 dpi (2x the shop's recommended
638 px). Three full-bleed designs on the same vivid gradient background
(deep navy field, sky glow top-left, cyan glow bottom-right, soft gloss):

- sticker-mark: the white trust-check mark centered (badge style),
- sticker-lockup: the horizontal lockup (mark + MZtech + dot) in white,
- sticker-web: the single-line MZtech.es wordmark (white + sky .es) that
  doubles as the web address.

Outputs SVG masters and PNGs (the round-ready web design at 1200 dpi,
2552 x 2552 px) into this folder.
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
WHITE, INK = "#ffffff", "#101038"
S = 1276  # 54 mm at 600 dpi

DEFS = (
    '<linearGradient id="check" gradientUnits="userSpaceOnUse" x1="24" y1="0" x2="96" y2="0">'
    f'<stop offset="0" stop-color="{CYAN}"/><stop offset="1" stop-color="{SKY}"/></linearGradient>'
    '<linearGradient id="pillar" gradientUnits="userSpaceOnUse" x1="0" y1="22" x2="0" y2="96">'
    f'<stop offset="0" stop-color="{NAVY}"/><stop offset="1" stop-color="{BLUE}"/></linearGradient>'
    '<linearGradient id="tile" x1="0" y1="0" x2="1" y2="1">'
    f'<stop offset="0" stop-color="{NAVY}"/><stop offset="1" stop-color="{BLUE}"/></linearGradient>'
)
VIVID_DEFS = (
    '<linearGradient id="field" x1="0" y1="0" x2="1" y2="1">'
    f'<stop offset="0" stop-color="{NAVY}"/>'
    f'<stop offset="1" stop-color="{BLUE}"/></linearGradient>'
    '<radialGradient id="glowTL" gradientUnits="userSpaceOnUse" cx="240" cy="200" r="1000">'
    f'<stop offset="0" stop-color="{SKY}" stop-opacity=".45"/>'
    '<stop offset="1" stop-color="#ffffff" stop-opacity="0"/></radialGradient>'
    '<radialGradient id="glowBR" gradientUnits="userSpaceOnUse" cx="1150" cy="1150" r="900">'
    f'<stop offset="0" stop-color="{CYAN}" stop-opacity=".35"/>'
    '<stop offset="1" stop-color="#ffffff" stop-opacity="0"/></radialGradient>'
    '<radialGradient id="gloss" gradientUnits="userSpaceOnUse" cx="380" cy="220" r="1100">'
    '<stop offset="0" stop-color="#ffffff" stop-opacity=".14"/>'
    '<stop offset="1" stop-color="#ffffff" stop-opacity="0"/></radialGradient>'
)
VIVID_BG = (
    f'<rect width="{S}" height="{S}" fill="url(#field)"/>'
    f'<rect width="{S}" height="{S}" fill="url(#glowTL)"/>'
    f'<rect width="{S}" height="{S}" fill="url(#glowBR)"/>'
    f'<rect width="{S}" height="{S}" fill="url(#gloss)"/>'
)


LIGHT_DEFS = (
    '<linearGradient id="lbase" x1="0" y1="0" x2="0" y2="1">'
    '<stop offset="0" stop-color="#dfe9f7"/>'
    '<stop offset=".62" stop-color="#eef3fa"/>'
    '<stop offset="1" stop-color="#eef3fa"/></linearGradient>'
    '<radialGradient id="lsky" gradientUnits="userSpaceOnUse" cx="190" cy="-60" r="740">'
    f'<stop offset="0" stop-color="{SKY}" stop-opacity=".50"/>'
    '<stop offset="1" stop-color="#ffffff" stop-opacity="0"/></radialGradient>'
    '<radialGradient id="lnavy" gradientUnits="userSpaceOnUse" cx="1120" cy="-110" r="900">'
    f'<stop offset="0" stop-color="{NAVY}" stop-opacity=".55"/>'
    '<stop offset="1" stop-color="#ffffff" stop-opacity="0"/></radialGradient>'
    '<radialGradient id="lblue" gradientUnits="userSpaceOnUse" cx="700" cy="-50" r="640">'
    f'<stop offset="0" stop-color="{BLUE}" stop-opacity=".38"/>'
    '<stop offset="1" stop-color="#ffffff" stop-opacity="0"/></radialGradient>'
)
LIGHT_BG = (
    f'<rect width="{S}" height="{S}" fill="url(#lbase)"/>'
    f'<rect width="{S}" height="{S}" fill="url(#lsky)"/>'
    f'<rect width="{S}" height="{S}" fill="url(#lnavy)"/>'
    f'<rect width="{S}" height="{S}" fill="url(#lblue)"/>'
)


def mark(pillar: str, check: str = "url(#check)"):
    return (
        '<g fill="none" stroke-width="15" stroke-linecap="round" stroke-linejoin="round">'
        f'<path d="M24 96V30" stroke="{pillar}"/>'
        f'<path d="M96 96V22" stroke="{pillar}"/>'
        f'<path d="M24 30L56 66L96 22" stroke="{check}"/></g>'
    )


def outline(text: str, size: float, color, tf: float = -0.02, ox: float = 0.0, oy: float = 0.0):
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
            f'<path transform="translate({ox + x:.2f},{oy:.2f}) scale({s:.6f},{-s:.6f})" '
            f'd="{pen.getCommands()}" fill="{c}"/>'
        )
        x += hmtx[cmap[ord(ch)]][0] * s + tf * size
    return "".join(parts), x - tf * size


def svg_doc(body: str, defs: str):
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="54mm" height="54mm" '
        f'viewBox="0 0 {S} {S}" role="img" aria-labelledby="t d">'
        f'<title id="t">MZtech sticker, 54 x 54 mm</title>'
        f'<defs>{defs}</defs>{body}</svg>'
    )


def save(name: str, svg: str, width: int = S, height: int = S, dpi: int = 600):
    (HERE / f"{name}.svg").write_text(svg)
    png = HERE / f"{name}.png"
    subprocess.run(
        ["rsvg-convert", "--format=png", f"--width={width}", f"--height={height}",
         f"--output={png}", str(HERE / f"{name}.svg")],
        check=True,
    )
    Image.open(png).convert("RGBA").save(png, dpi=(dpi, dpi))
    print(f"built {name}.svg/.png ({width}x{height}, {dpi} dpi)")


def build_mark():
    """Navy gradient tile with the white mark (square badge style)."""
    scale = 4.466  # same proportions as the 800px avatar
    off_x = (S - 164 * scale) / 2
    off_y = (S - 120 * scale) / 2
    body = (
        f'<rect width="{S}" height="{S}" fill="url(#tile)"/>'
        f'<g transform="translate({off_x:.1f},{off_y:.1f}) scale({scale:.3f})">{mark(WHITE)}</g>'
    )
    save("sticker-mark-54x54", svg_doc(body, DEFS))


def build_lockup():
    """Vivid gradient with the horizontal lockup in white, centered."""
    main, main_w = outline("MZtech", 68, WHITE)
    dot_r = 0.0823 * 68
    dot_x = 178 + main_w + 0.06 * 68
    lw, lh = 465, 168
    k = S * 0.86 / lw
    tx, ty = (S - lw * k) / 2, (S - lh * k) / 2
    body = (
        VIVID_BG
        + f'<g transform="translate({tx:.1f},{ty:.1f}) scale({k:.4f})">'
        + f'<g transform="translate(24,24)">{mark(WHITE)}</g>'
        + f'<g transform="translate(178,116)">{main}</g>'
        + f'<circle cx="{dot_x:.2f}" cy="{116 - dot_r:.2f}" r="{dot_r:.2f}" fill="{SKY}"/>'
        + "</g>"
    )
    save("sticker-lockup-54x54", svg_doc(body, DEFS + VIVID_DEFS))


def build_web():
    """Vivid gradient with the white mark above and the MZtech.es wordmark
    below (web address) — stacked, centered for the round cut."""
    import math

    tf = -0.015

    def w(t, f):
        return outline(t, f, "#000000", tf)[1]

    # Fit the stacked block inside the safety circle (~86% of the diameter):
    # iterate the text size down until text and mark clear the chord widths.
    rs = 0.86 * S / 2
    margin = 35
    mark_s = 3.9
    gap = 0.12 * S
    fs = 200.0
    while fs > 60:
        cap = 0.70 * fs
        mark_h, mark_w = 89 * mark_s, 87 * mark_s
        block = mark_h + gap + cap
        top = (S - block) / 2
        baseline = top + mark_h + gap + cap
        d_text = abs((baseline - cap / 2) - S / 2)
        d_mark = abs((top + mark_h / 2) - S / 2)
        half_text = (w("MZtech", fs) + w(".es", fs)) / 2 + margin
        chord_text = math.sqrt(max(rs**2 - d_text**2, 0))
        chord_mark = math.sqrt(max(rs**2 - d_mark**2, 0))
        if half_text <= chord_text and mark_w / 2 + margin <= chord_mark:
            break
        fs -= 4
    main, main_w = outline("MZtech", fs, NAVY, tf)
    suf, suf_w = outline(".es", fs, CYAN, tf)
    x0 = (S - main_w - suf_w) / 2
    cap = 0.70 * fs
    baseline = 0

    # Mark above the wordmark, both centered on the canvas
    mark_w = 87 * mark_s
    block = 89 * mark_s + gap + cap
    top = (S - block) / 2
    tx = S / 2 - 60 * mark_s
    ty = top - 14.5 * mark_s
    baseline = top + 89 * mark_s + gap + cap
    x0 = (S - main_w - suf_w) / 2
    x_suf = x0 + main_w
    # ".es" in cyan->sky, applied via a clip rect in root coordinates
    suf_clip, _ = outline(".es", fs, "#000000", tf, ox=x_suf, oy=baseline)
    sg = (
        f'<linearGradient id="suffix" gradientUnits="userSpaceOnUse" '
        f'x1="{x_suf:.1f}" y1="0" x2="{x_suf + suf_w:.1f}" y2="0">'
        f'<stop offset="0" stop-color="{CYAN}"/><stop offset="1" stop-color="{SKY}"/></linearGradient>'
        f'<clipPath id="suffixClip">{suf_clip}</clipPath>'
    )
    body = (
        LIGHT_BG
        + f'<g transform="translate({tx:.1f},{ty:.1f}) scale({mark_s:.3f})">{mark("url(#pillar)")}</g>'
        + f'<g transform="translate({x0:.1f},{baseline:.1f})">{main}</g>'
        + f'<rect width="{S}" height="{S}" fill="url(#suffix)" clip-path="url(#suffixClip)"/>'
    )
    name = "sticker-web-54x54"
    (HERE / f"{name}.svg").write_text(svg_doc(body, DEFS + LIGHT_DEFS + sg))
    png = HERE / f"{name}.png"
    subprocess.run(
        ["rsvg-convert", "--format=png", "--width=2552", "--height=2552",
         f"--output={png}", str(HERE / f"{name}.svg")],
        check=True,
    )
    Image.open(png).convert("RGBA").save(png, dpi=(1200, 1200))
    print(f"built {name}.svg/.png (2552x2552, 1200 dpi)")


if __name__ == "__main__":
    build_mark()
    build_lockup()
    build_web()
