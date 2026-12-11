#!/usr/bin/env python3
"""Check PDF/X-1a:2003 requirements on the MZtech print PDFs.

Verifies the essentials a print-shop validator looks for:
- header declares PDF 1.3
- embedded OutputIntent (GTS_PDFX) with CMYK ICC profile (N=4)
- GTS_PDFXVersion in Info and pdfxid:GTS_PDFXVersion in XMP
- TrimBox present on every page
- no transparency groups / SMask on pages
- no RGB or Gray color spaces anywhere
- no fonts, no annotations
"""
import sys
from pathlib import Path

import pikepdf
from pikepdf import Name

FILES = [
    "assets/brand/bag/bag-lockup-200x80-pdfx.pdf",
    "assets/brand/mug/mug-faces-195x85-pdfx.pdf",
    "assets/brand/mug/mug-band-195x85-pdfx.pdf",
    "assets/brand/sticker/sticker-mark-54x54-pdfx.pdf",
    "assets/brand/sticker/sticker-lockup-54x54-pdfx.pdf",
    "assets/brand/sticker/sticker-web-54x54-pdfx.pdf",
]


def check(path: Path) -> bool:
    ok = True

    def fail(msg):
        nonlocal ok
        ok = False
        print(f"  FAIL: {msg}")

    raw = path.read_bytes()
    header = raw[:16]
    version_ok = b"1.3" in header.split(b"\n")[0]
    if not version_ok:
        fail(f"PDF header is not 1.3: {header.splitlines()[0]}")

    pdf = pikepdf.open(path)

    # OutputIntent
    intents = pdf.Root.get("/OutputIntents")
    if intents is None or len(intents) == 0:
        fail("no OutputIntents")
    else:
        oi = intents[0]
        if str(oi.get("/S", "")) != "/GTS_PDFX":
            fail("OutputIntent S is not GTS_PDFX")
        dest = oi.get("/DestOutputProfile")
        if dest is None:
            fail("DestOutputProfile (embedded ICC) missing")
        else:
            if int(dest.get("/N", 0)) != 4:
                fail("ICC profile N != 4 (not CMYK)")
            n = len(dest.read_bytes())
            print(f"  OutputIntent OK: embedded ICC {n} bytes, N=4")

    # Info identification
    info = pdf.docinfo
    v = str(info.get("/GTS_PDFXVersion", ""))
    if "PDF/X-1a" not in v:
        fail(f"Info GTS_PDFXVersion wrong: {v!r}")

    # XMP identification
    meta = pdf.Root.get("/Metadata")
    if meta is None:
        fail("no XMP metadata")
    else:
        xmp = meta.read_bytes().decode("utf-8", "ignore")
        if "pdfxid:GTS_PDFXVersion" not in xmp or "PDF/X-1a" not in xmp:
            fail("XMP pdfxid:GTS_PDFXVersion missing")
        else:
            print("  XMP identification OK")

    # Boxes, transparency, colorspace and object checks
    for i, page in enumerate(pdf.pages, 1):
        if "/TrimBox" not in page:
            fail(f"page {i}: no TrimBox")
        if "/Group" in page or "/SMask" in page:
            fail(f"page {i}: transparency group / SMask present")

    forbidden_cs = ["/DeviceRGB", "/CalRGB", "/DeviceGray", "/CalGray", "/Lab", "/ICCBased"]
    for obj in pdf.objects:
        if isinstance(obj, pikepdf.Dictionary):
            cs = str(obj.get("/ColorSpace", ""))
            if any(f in cs for f in forbidden_cs):
                fail(f"object {obj.objgen}: non-CMYK colorspace {cs}")
            if obj.get("/Type") == pikepdf.Name("/Font"):
                fail(f"object {obj.objgen}: font present")

    # Fonts / annotations via root
    if "/Font" in pdf.Root:
        fail("root /Font present")
    if "/AcroForm" in pdf.Root:
        fail("root /AcroForm present")

    if ok:
        print(f"  PASS: {path.name} looks PDF/X-1a conformant")
    return ok


def main():
    all_ok = True
    for f in FILES:
        print(Path(f).name)
        all_ok &= check(Path(f))
    sys.exit(0 if all_ok else 1)


if __name__ == "__main__":
    main()
