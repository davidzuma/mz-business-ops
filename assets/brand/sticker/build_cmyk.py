#!/usr/bin/env python3
"""Build print-shop CMYK exports for the MZtech 54x54 mm sticker designs.

For each sticker SVG this produces:
- a CMYK vector PDF (page exactly 54 x 54 mm, no crop marks; the mark tile
  is full-bleed, the lockup version keeps a transparent background = no ink),
- a CMYK TIFF rasterized at 600 dpi (1276 x 1276 px), ICC-converted with the
  macOS Generic CMYK profile (white = 0,0,0,0 = no ink).
"""
import subprocess
from pathlib import Path

from PIL import Image, ImageCms

HERE = Path(__file__).resolve().parent
DESIGNS = ["sticker-mark-54x54", "sticker-lockup-54x54", "sticker-web-54x54"]


def main():
    in_p = ImageCms.getOpenProfile("/System/Library/ColorSync/Profiles/sRGB Profile.icc")
    out_p = ImageCms.getOpenProfile("/System/Library/ColorSync/Profiles/Generic CMYK Profile.icc")
    transform = ImageCms.buildTransform(in_p, out_p, "RGB", "CMYK", renderingIntent=0)

    for name in DESIGNS:
        svg = HERE / f"{name}.svg"
        rgb_pdf = HERE / f"{name}-rgb.pdf"
        cmyk_pdf = HERE / f"{name}-cmyk.pdf"
        cmyk_tiff = HERE / f"{name}-cmyk.tiff"

        subprocess.run(
            ["rsvg-convert", "--format=pdf", f"--output={rgb_pdf}", str(svg)], check=True
        )
        subprocess.run(
            ["gs", "-o", str(cmyk_pdf), "-sDEVICE=pdfwrite", "-dCompatibilityLevel=1.3",
             "-sColorConversionStrategy=CMYK", "-dProcessColorModel=/DeviceCMYK",
             "-dPDFSETTINGS=/prepress", str(rgb_pdf)],
            check=True, capture_output=True,
        )
        rgb_pdf.unlink()

        png = HERE / f"{name}-600dpi.png"
        subprocess.run(
            ["rsvg-convert", "--format=png", f"--width=1276", f"--height=1276",
             f"--output={png}", str(svg)], check=True,
        )
        rgba = Image.open(png).convert("RGBA")
        bg = Image.new("RGBA", rgba.size, (255, 255, 255, 255))
        rgb = Image.alpha_composite(bg, rgba).convert("RGB")
        cmyk = ImageCms.applyTransform(rgb, transform)
        cmyk.save(cmyk_tiff, dpi=(600, 600), compression="tiff_lzw")
        png.unlink()
        print(f"built {cmyk_pdf.name} and {cmyk_tiff.name}")


if __name__ == "__main__":
    main()
