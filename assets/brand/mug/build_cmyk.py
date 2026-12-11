#!/usr/bin/env python3
"""Build print-shop CMYK exports for the MZtech mug designs.

For each mug SVG (195 x 85 mm) this produces:
- a CMYK vector PDF (page exactly 195 x 85 mm, no crop marks, unpainted
  background = no ink on the transparent design),
- a CMYK TIFF rasterized at 600 dpi (4606 x 2008 px), ICC-converted with the
  macOS Generic CMYK profile (white = 0,0,0,0 = no ink).
"""
import subprocess
from pathlib import Path

from PIL import Image, ImageCms

HERE = Path(__file__).resolve().parent
DESIGNS = ["mug-faces-195x85", "mug-band-195x85"]
W6, H6 = 4606, 2008  # 195 x 85 mm at 600 dpi


def main():
    in_p = ImageCms.getOpenProfile("/System/Library/ColorSync/Profiles/sRGB Profile.icc")
    out_p = ImageCms.getOpenProfile("/System/Library/ColorSync/Profiles/Generic CMYK Profile.icc")
    transform = ImageCms.buildTransform(in_p, out_p, "RGB", "CMYK", renderingIntent=0)

    for name in DESIGNS:
        svg = HERE / f"{name}.svg"
        rgb_pdf = HERE / f"{name}-rgb.pdf"
        cmyk_pdf = HERE / f"{name}-cmyk.pdf"
        cmyk_tiff = HERE / f"{name}-cmyk.tiff"

        # Vector PDF, then CMYK conversion with Ghostscript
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

        # 600 dpi CMYK TIFF (flatten onto white = 0,0,0,0 in CMYK = no ink)
        png = HERE / f"{name}-600dpi.png"
        subprocess.run(
            ["rsvg-convert", "--format=png", f"--width={W6}", f"--height={H6}",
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
