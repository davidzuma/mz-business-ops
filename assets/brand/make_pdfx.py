#!/usr/bin/env python3
"""Stamp PDF/X-1a:2003 conformance onto the MZtech CMYK print PDFs.

Takes the Ghostscript-converted CMYK PDFs (bag + mug designs) and adds what
PDF/X-1a requires beyond CMYK-only content:
- an embedded OutputIntent (GTS_PDFX) with the CMYK ICC profile,
- TrimBox (and BleedBox) on every page, equal to MediaBox,
- GTS_PDFXVersion / GTS_PDFXConformance in the Info dictionary,
- XMP identification (pdfxid namespace).

The artwork already satisfies the rest: all colors CMYK, no transparency,
no fonts, no crop marks, no annotations.
"""
import sys
from pathlib import Path

import pikepdf
from pikepdf import Array, Dictionary, Name, String

ICC = Path("/System/Library/ColorSync/Profiles/Generic CMYK Profile.icc").read_bytes()

# 360imprimir's own guide saves with the Photoshop [PDF/X-1a:2001] preset,
# so their validator keys on the :2001 variant (PDF 1.3 based).
PDFX_VERSION = "PDF/X-1a:2001"
NOW = "2026-12-11T10:55:00Z"
XMP_TEMPLATE = """<?xpacket begin="\\uFEFF" id="W5M0MpCehiHzreSzNTczkc9d"?>
<x:xmpmeta xmlns:x="adobe:ns:meta/" x:xmptk="MZtech">
 <rdf:RDF xmlns:rdf="http://www.w3.org/1999/02/22-rdf-syntax-ns#">
  <rdf:Description rdf:about=""
    xmlns:dc="http://purl.org/dc/elements/1.1/"
    xmlns:xmp="http://ns.adobe.com/xap/1.0/"
    xmlns:pdf="http://ns.adobe.com/pdf/1.3/"
    xmlns:pdfxid="http://www.npes.org/pdfx/ns/id/">
   <dc:format>application/pdf</dc:format>
   <dc:title><rdf:Alt><rdf:li xml:lang="x-default">{title}</rdf:li></rdf:Alt></dc:title>
   <xmp:CreateDate>{now}</xmp:CreateDate>
   <xmp:ModifyDate>{now}</xmp:ModifyDate>
   <xmp:MetadataDate>{now}</xmp:MetadataDate>
   <xmp:CreatorTool>MZtech print pipeline</xmp:CreatorTool>
   <pdf:Producer>MZtech print pipeline (pikepdf)</pdf:Producer>
   <pdfxid:GTS_PDFXVersion>{version}</pdfxid:GTS_PDFXVersion>
   <pdfxid:GTS_PDFXConformance>{version}</pdfxid:GTS_PDFXConformance>
  </rdf:Description>
 </rdf:RDF>
</x:xmpmeta>
<?xpacket end="w"?>"""


def stamp(src: Path, title: str):
    pdf = pikepdf.open(src)

    # Embedded OutputIntent: the destination CMYK ICC profile
    icc = pdf.make_stream(ICC)
    icc[Name("/N")] = 4
    output_intent = Dictionary(
        Type=Name("/OutputIntent"),
        S=Name("/GTS_PDFX"),
        OutputConditionIdentifier=String("Generic CMYK Profile"),
        OutputCondition=String("Generic CMYK Profile (ICB)"),
        RegistryName=String("http://www.color.org"),
        Info=String("Generic CMYK Profile"),
        DestOutputProfile=icc,
    )
    pdf.Root.OutputIntents = Array([output_intent])

    # TrimBox/BleedBox equal to MediaBox on every page
    for page in pdf.pages:
        if "/MediaBox" in page:
            page.TrimBox = page.MediaBox
            page.BleedBox = page.MediaBox

    # Info dictionary identification
    info = pdf.docinfo
    info[Name("/GTS_PDFXVersion")] = String(PDFX_VERSION)
    info[Name("/GTS_PDFXConformance")] = String(PDFX_VERSION)
    if Name("/Trapped") not in info:
        info[Name("/Trapped")] = Name("/False")

    # XMP identification
    xmp = XMP_TEMPLATE.format(title=title, version=PDFX_VERSION, now=NOW)
    pdf.Root.Metadata = pdf.make_stream(xmp.encode("utf-8"))
    pdf.Root.Metadata[Name("/Type")] = Name("/Metadata")
    pdf.Root.Metadata[Name("/Subtype")] = Name("/XML")

    dst = src.with_name(src.stem.replace("-cmyk", "") + "-pdfx.pdf")
    # PDF/X-1a:2003 is based on PDF 1.3
    try:
        pdf.save(dst, min_version="1.3", force_version="1.3")
    except TypeError:
        pdf.save(dst)
    pdf.close()
    print(f"stamped {dst.name}")


def main():
    jobs = [
        (Path("assets/brand/bag/bag-lockup-200x80-cmyk.pdf"),
         "MZtech tote bag, 200x80 mm"),
        (Path("assets/brand/mug/mug-faces-195x85-cmyk.pdf"),
         "MZtech mug, faces design, 195x85 mm"),
        (Path("assets/brand/mug/mug-band-195x85-cmyk.pdf"),
         "MZtech mug, band design, 195x85 mm"),
        (Path("assets/brand/sticker/sticker-mark-54x54-cmyk.pdf"),
         "MZtech sticker, mark tile, 54x54 mm"),
        (Path("assets/brand/sticker/sticker-lockup-54x54-cmyk.pdf"),
         "MZtech sticker, lockup, 54x54 mm"),
        (Path("assets/brand/sticker/sticker-web-54x54-cmyk.pdf"),
         "MZtech sticker, web wordmark, 54x54 mm"),
    ]
    for src, title in jobs:
        stamp(src, title)


if __name__ == "__main__":
    sys.exit(main())
