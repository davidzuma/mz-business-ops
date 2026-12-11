#!/usr/bin/env python3
"""Build MZtech mug designs for a 195 x 85 mm wrap print area.

Canvas: 2303 x 1004 px = 195 x 85 mm at 300 dpi. The print wraps the mug;
x=0 meets x=2303 at the back seam (near the handle), so designs keep their
content in two half-width "faces" or use a seam-matching symmetric field.

Design 1 (faces): left face = trust-check monogram + MZtech.es lockup,
right face = the proposal slogan with the cyan "trust." accent. Transparent.
Design 2 (band): full-bleed glossy gradient with a giant MZtech.es line,
gradient symmetric so both wrap edges match at the seam.

Outputs SVG masters and 300 dpi PNGs into this folder.
"""
import subprocess
from pathlib import Path

from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
POP600 = ROOT / "templates/proposal/fonts/Poppins-600.woff2"
POP500 = ROOT / "templates/proposal/fonts/Poppins-500.woff2"

NAVY, BLUE, CYAN, SKY = "#282769", "#1a407e", "#178dc2", "#16add8"
W, H = 2303, 1004
CENTER_Y = H / 2
GRAD = (
    '<linearGradient id="pillar" gradientUnits="userSpaceOnUse" x1="0" y1="22" x2="0" y2="96">'
    f'<stop offset="0" stop-color="{NAVY}"/><stop offset="1" stop-color="{BLUE}"/></linearGradient>'
    '<linearGradient id="check" gradientUnits="userSpaceOnUse" x1="24" y1="0" x2="96" y2="0">'
    f'<stop offset="0" stop-color="{CYAN}"/><stop offset="1" stop-color="{SKY}"/></linearGradient>'
)


def measurer(font_path):
    font = TTFont(font_path)
    gs = font.getGlyphSet()
    cmap = font.getBestCmap()
    hmtx = font["hmtx"]
    upm = font["head"].unitsPerEm

    def width(text, size, tf=-0.02):
        s = size / upm
        return sum(hmtx[cmap[ord(ch)]][0] for ch in text) * s + (len(text) - 1) * tf * size

    def outline(text, size, colors, tf=-0.02, ox=0.0, oy=0.0):
        """colors: single color or list of per-glyph colors. ox/oy offset each
        glyph's transform (used to bake positions into clipPath shapes)."""
        s = size / upm
        x = 0.0
        parts = []
        for i, ch in enumerate(text):
            pen = SVGPathPen(gs)
            gs[cmap[ord(ch)]].draw(pen)
            color = colors[i] if isinstance(colors, list) else colors
            parts.append(
                f'<path transform="translate({ox + x:.2f},{oy:.2f}) scale({s:.7f},{-s:.7f})" '
                f'd="{pen.getCommands()}" fill="{color}"/>'
            )
            x += hmtx[cmap[ord(ch)]][0] * s + tf * size
        return "".join(parts), x - tf * size

    return width, outline


def mark(scale, pillar="url(#pillar)", check="url(#check)"):
    """Trust-check M: two pillars with the cyan check as the middle stroke."""
    return (
        f'<g transform="scale({scale})" fill="none" stroke-width="15" '
        f'stroke-linecap="round" stroke-linejoin="round">'
        f'<path d="M24 96V30" stroke="{pillar}"/>'
        f'<path d="M96 96V22" stroke="{pillar}"/>'
        f'<path d="M24 30L56 66L96 22" stroke="{check}"/></g>'
    )


def save(name, svg):
    (HERE / f"{name}.svg").write_text(svg)
    png = HERE / f"{name}.png"
    subprocess.run(
        ["rsvg-convert", "--format=png", f"--width={W}", f"--height={H}",
         f"--output={png}", str(HERE / f"{name}.svg")],
        check=True,
    )
    Image.open(png).convert("RGBA").save(png, dpi=(300, 300))
    print(f"built {name}.svg/.png ({W}x{H}, 300 dpi)")


def design_faces():
    """Left face: the full lockup (mark + MZtech name). Right: slogan."""
    face_left = 1120
    w600, o600 = measurer(POP600)
    # Same composition as assets/brand/logo/lockup.svg (mark + "MZtech."
    # wordmark with cyan dot), scaled so the lockup fills the face.
    GAP_M = 34
    fs_per_s = 50.857  # text cap (0.7*fs) matches mark height (89*s) at 2.5:1
    coef_text = (w600("MZtech", 100, 0) / 100) + 0.225  # text + dot advance
    s = (face_left - 2 * 60) / (87 + GAP_M + fs_per_s * coef_text)
    fs = fs_per_s * s
    cap = 0.70 * fs
    baseline = CENTER_Y + cap / 2
    main, main_w = o600("MZtech", fs, "url(#wm)")
    dot_r = 0.0823 * fs
    x = (face_left - (87 + GAP_M) * s - main_w - 0.06 * fs - 2 * dot_r) / 2
    x_text = x + (87 + GAP_M) * s
    x_dot = x_text + main_w + 0.06 * fs
    # Mark sits like in lockup.svg: grid y=96 lands on the text baseline.
    lockup = (
        f'<g transform="translate({x:.1f},{baseline - 96 * s:.1f}) scale({s:.3f})">{mark(1)}</g>'
        f'<g transform="translate({x_text:.1f},{baseline:.1f})">{main}</g>'
        f'<circle cx="{x_dot:.1f}" cy="{baseline - dot_r:.1f}" r="{dot_r:.1f}" fill="url(#dotg)"/>'
    )
    fg = (
        '<linearGradient id="wm" x1="0" y1="0" x2="1" y2="0">'
        f'<stop offset="0" stop-color="{NAVY}"/><stop offset="1" stop-color="{BLUE}"/></linearGradient>'
        '<linearGradient id="dotg" x1="0" y1="0" x2="1" y2="0">'
        f'<stop offset="0" stop-color="{CYAN}"/><stop offset="1" stop-color="{SKY}"/></linearGradient>'
    )

    # --- Right face: slogan like the LinkedIn banner ---
    face_r0, face_r1 = 1150, W - 55
    t2 = "We build trust."
    fs2 = (face_r1 - face_r0 - 110) / (w600(t2, 100, 0) / 100)
    fs1 = 0.64 * fs2
    t1 = "We don\u2019t build software."
    l1, w1 = o600(t1, fs1, NAVY, -0.005)
    # "We build " ink; "trust." gets a cyan->sky gradient spanning exactly that
    # word, applied via a clip rect so the gradient lives in root coordinates.
    plain, plain_w = o600("We build ", fs2, "#101038", -0.02)
    _, trust_w = o600("trust.", fs2, "#101038", -0.02)
    _, w2 = o600(t2, fs2, "#101038", -0.02)
    x2 = (face_r0 + face_r1) / 2 - w2 / 2
    x_trust = x2 + plain_w
    cap1, cap2 = 0.70 * fs1, 0.70 * fs2
    gap_lines = 0.42 * fs1
    block = cap1 + gap_lines + cap2
    top = CENTER_Y - block / 2
    b1 = top + cap1
    b2 = b1 + gap_lines + cap2
    # clipPath children must be shapes, so bake glyph offsets into each path.
    trust_clip, _ = o600("trust.", fs2, "#000000", -0.02, ox=x_trust, oy=b2)
    tg = (
        f'<linearGradient id="trust" gradientUnits="userSpaceOnUse" '
        f'x1="{x_trust:.1f}" y1="0" x2="{x_trust + trust_w:.1f}" y2="0">'
        f'<stop offset="0" stop-color="{CYAN}"/><stop offset="1" stop-color="{SKY}"/></linearGradient>'
        f'<clipPath id="trustClip">{trust_clip}</clipPath>'
    )
    rule_w, rule_gap = 120, 46
    slogan = (
        f'<rect x="{x2:.1f}" y="{b1 - cap1 - rule_gap - 8:.1f}" width="{rule_w}" height="8" '
        f'rx="4" fill="{CYAN}"/>'
        f'<g transform="translate({x2 - (w1 - w2) / 2:.1f},{b1:.1f})">{l1}</g>'
        f'<g transform="translate({x2:.1f},{b2:.1f})">{plain}</g>'
        f'<rect width="{W}" height="{H}" fill="url(#trust)" clip-path="url(#trustClip)"/>'
    )

    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="195mm" height="85mm" '
        f'viewBox="0 0 {W} {H}" role="img" aria-labelledby="t d">'
        f'<title id="t">MZtech mug wrap, faces design</title>'
        f'<desc id="d">Transparent mug design: the MZtech lockup (mark with name) on the '
        f'left face, and the slogan We don\u2019t build software, We build trust on the right face.</desc>'
        f'<defs>{GRAD}{fg}{tg}</defs>{lockup}{slogan}</svg>'
    )
    save("mug-faces-195x85", svg)


def design_band():
    """Full-bleed glossy gradient band, symmetric so the seam matches."""
    w600, o600 = measurer(POP600)
    t = "MZtech.es"
    tf = -0.02
    target = W - 2 * 90
    coef = w600(t, 100, tf) / 100
    fs = target / coef
    parts = []
    x = 0.0
    s = fs / TTFont(POP600)["head"].unitsPerEm
    font = TTFont(POP600)
    for i, ch in enumerate(t):
        pen = SVGPathPen(font.getGlyphSet())
        font.getGlyphSet()[font.getBestCmap()[ord(ch)]].draw(pen)
        color = "#ffffff" if i < 6 else SKY
        parts.append(
            f'<path transform="translate({x:.2f},0) scale({s:.7f},{-s:.7f})" '
            f'd="{pen.getCommands()}" fill="{color}"/>'
        )
        x += font["hmtx"][font.getBestCmap()[ord(ch)]][0] * s + tf * fs
    baseline = CENTER_Y + 0.70 * fs / 2
    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="195mm" height="85mm" '
        f'viewBox="0 0 {W} {H}" role="img" aria-labelledby="t d">'
        f'<title id="t">MZtech mug wrap, band design</title>'
        f'<desc id="d">Full-wrap glossy gradient band in brand blues with a giant '
        f'MZtech.es line; gradient is symmetric so the back seam matches.</desc>'
        f'<defs>'
        f'<linearGradient id="field" x1="0" y1="0" x2="1" y2="0">'
        f'<stop offset="0" stop-color="{BLUE}"/><stop offset=".5" stop-color="{CYAN}"/>'
        f'<stop offset="1" stop-color="{BLUE}"/></linearGradient>'
        f'<radialGradient id="gloss" gradientUnits="userSpaceOnUse" '
        f'cx="1150" cy="-80" r="1200"><stop offset="0" stop-color="#ffffff" stop-opacity=".26"/>'
        f'<stop offset="1" stop-color="#ffffff" stop-opacity="0"/></radialGradient>'
        f'</defs>'
        f'<rect width="{W}" height="{H}" fill="url(#field)"/>'
        f'<rect width="{W}" height="{H}" fill="url(#gloss)"/>'
        f'<g transform="translate({(W - x + tf * fs) / 2:.1f},{baseline:.1f})">{"".join(parts)}</g>'
        f'</svg>'
    )
    save("mug-band-195x85", svg)


if __name__ == "__main__":
    design_faces()
    design_band()
