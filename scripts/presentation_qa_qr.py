"""Add the explicitly requested website QR to Q&A, without moving source objects."""
from pathlib import Path
from pptx.util import Inches
from presentation_structure import PAGES

ROOT = Path(__file__).resolve().parents[1]
URL = 'https://website-electromobility.mclement.ch/'
NAME = 'Q&A website QR code'
ASSET = ROOT / 'design/presentation-assets/qr/website.png'


def apply(prs):
    index = next(i for i, page in enumerate(PAGES) if page['sourceNumber'] == 16)
    slide = prs.slides[index]
    if any(shape.name == NAME for shape in slide.shapes):
        return
    picture = slide.shapes.add_picture(str(ASSET), Inches(.65), Inches(4.5),
                                       width=Inches(2.1), height=Inches(2.1))
    picture.name = NAME
    picture.element.xpath('./p:nvPicPr/p:cNvPr')[0].set('descr', 'QR code: ' + URL)


def apply_cover(prs):
    """6 December follow-up: add the same website QR to the opening slide."""
    slide = prs.slides[0]
    name = 'Cover website QR code'
    if any(shape.name == name for shape in slide.shapes):
        return
    picture = slide.shapes.add_picture(str(ASSET), Inches(.9), Inches(4.2),
                                       width=Inches(2.1), height=Inches(2.1))
    picture.name = name
    picture.element.xpath('./p:nvPicPr/p:cNvPr')[0].set('descr', 'QR code: ' + URL)
