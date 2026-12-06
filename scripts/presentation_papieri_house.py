"""Slide 11: editable apartment-building/garage illustration (6 December 2026).

Apply to the latest verified final deck for a narrow release. Original data,
notes, title, subtitle and footer stay intact; only the six assumption rows move.
"""
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE, MSO_CONNECTOR
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from presentation_structure import PAGES

PREFIX = 'Papieri house · '
ROW_IDS = [(157,158,159),(160,161,162),(163,164,165),
           (166,167,168),(169,170,171),(172,173,174)]
CALLOUTS = ['270', 'Wohnungen', '70 %', 'mit Parkplatz', '12 %',
            'mit E-Auto', 'Tiefgarage · 6 Ladepunkte']

def apply(prs):
    slide = prs.slides[next(i for i,p in enumerate(PAGES) if p['number']==11)]
    if any(s.name.startswith(PREFIX) for s in slide.shapes):
        return
    shapes = {s.shape_id:s for s in slide.shapes}

    def bounds(s,x,y,w,h):
        s.left,s.top,s.width,s.height = map(Inches,(x,y,w,h))

    def style(s,size,color,bold=False,align=PP_ALIGN.LEFT):
        tf=s.text_frame
        tf.margin_left=tf.margin_right=tf.margin_top=tf.margin_bottom=0
        tf.word_wrap=True
        tf.vertical_anchor=MSO_ANCHOR.MIDDLE
        for p in tf.paragraphs:
            p.alignment=align; p.space_before=p.space_after=Pt(0);p.line_spacing=1
            for f in [p.font,*[r.font for r in p.runs]]:
                f.name='Liberation Sans';f.size=Pt(size);f.bold=bold
                f.color.rgb=RGBColor.from_string(color)

    for i,(panel,label,value) in enumerate(ROW_IDS):
        y=1.98+i*.61
        bounds(shapes[panel],5.20,y,7.48,.54)
        bounds(shapes[label],5.40,y+.035,5.17,.47)
        style(shapes[label],16,'58615C')
        bounds(shapes[value],10.69,y+.035,1.77,.47)
        style(shapes[value],18,'28563B',True,PP_ALIGN.RIGHT)

    def rect(name,x,y,w,h,color,rounding=False):
        s=slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE if rounding else MSO_SHAPE.RECTANGLE,
                                *map(Inches,(x,y,w,h)))
        s.name=PREFIX+name;s.fill.solid();s.fill.fore_color.rgb=RGBColor.from_string(color)
        s.line.fill.background()
        if rounding:s.adjustments[0]=.10
        return s

    def line(name,x1,y1,x2,y2,color,width=1):
        s=slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT,*map(Inches,(x1,y1,x2,y2)))
        s.name=PREFIX+name;s.line.color.rgb=RGBColor.from_string(color);s.line.width=Pt(width)
        return s

    def label(text,x,y,w,h,size,color,bold=False):
        s=slide.shapes.add_textbox(*map(Inches,(x,y,w,h)))
        s.name=PREFIX+text;s.text=text;style(s,size,color,bold)
        return s

    rect('illustration panel',.65,1.98,4.35,3.59,'FFFFFF',True)
    # Flat-roof apartment block, deliberately schematic rather than a property photo.
    rect('building',1.02,2.28,2.17,2.43,'23262B')
    rect('roof cap',.96,2.22,2.29,.09,'28563B')
    for row in range(5):
        for col in range(5):
            rect(f'window {row+1}-{col+1}',1.18+col*.40,2.48+row*.43,.25,.25,
                 'EAF0EB' if (row+col)%3 else 'FFFFFF')
    # Three aligned callouts match the assumptions in the unchanged subtitle.
    for y,big,small in [(2.40,'270','Wohnungen'),(3.18,'70 %','mit Parkplatz'),
                        (3.96,'12 %','mit E-Auto')]:
        label(big,3.43,y,1.35,.32,22,'28563B',True)
        label(small,3.43,y+.34,1.35,.24,12,'58615C')
    # Six visibly connected wallboxes in a distinct below-ground garage.
    rect('garage',.91,4.71,3.83,.59,'EAF0EB')
    line('ground line',.86,4.71,4.79,4.71,'748178',1.2)
    line('power bus',1.20,4.81,4.36,4.81,'748178',1)
    for i in range(6):
        x=1.14+i*.58
        line(f'charger supply {i+1}',x+.12,4.81,x+.12,4.90,'748178',1)
        rect(f'charger {i+1}',x,4.89,.25,.30,'28563B',True)
        rect(f'charger display {i+1}',x+.065,4.94,.12,.055,'FFFFFF')
        line(f'cable side {i+1}',x+.29,4.97,x+.29,5.17,'28563B',1)
        line(f'cable base {i+1}',x+.25,5.17,x+.29,5.17,'28563B',1)
    label('Tiefgarage · 6 Ladepunkte',.98,5.34,3.76,.18,11,'58615C')
    return prs
