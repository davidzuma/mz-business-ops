#!/usr/bin/env python3
"""Build print-shop CMYK exports for the MZtech tote-bag design (200x80 mm).

Produces:
- a CMYK vector PDF (page exactly 200 x 80 mm, no crop marks, transparent
  background = no ink),
- a CMYK TIFF rasterized at 600 dpi (4724 x 1890 px), ICC-converted with the
  macOS Generic CMYK profile (white = 0,0,0,0 = no ink).
"""
import subprocess
from pathlib import Path

from PIL import Image, ImageCms

HERE = Path(__file__).resolve().parent
DESIGNS = {"bag-lockup-200x80": (4724, 1890)}


def main():
    in_p = ImageCms.getOpenProfile("/System/Library/ColorSync/Profiles/sRGB Profile.icc")
    out_p = ImageCms.getOpenProfile("/System/Library/ColorSync/Profiles/Generic CMYK Profile.icc")
    transform = ImageCms.buildTransform(in_p, out_p, "RGB", "CMYK", renderingIntent=0)

    for name, (w, h) in DESIGNS.items():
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
            ["rsvg-convert", "--format=png", f"--width={w}", f"--height={h}",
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
