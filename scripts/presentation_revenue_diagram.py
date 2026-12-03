"""Archived rejected native rendering of the supplied revenue diagram.

Not used by the build: the user requires the exact original artwork, including
its icons and appearance. See the latest page-10 pass in presentation_design_refresh.

Historical experiment from the earlier 3 December follow-up, now superseded.
Original supplied artwork remains in design/presentation-assets as provenance.
"""
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN


def draw(slide, kit):
    # Import lazily: called from the main design pass after its helpers exist.
    from presentation_design_refresh import panel, style, GREEN, WHITE, MUTED, INK

    def label(value, x, y, w, h, size=18, color=INK, bold=False, align=PP_ALIGN.LEFT):
        sh = slide.shapes.add_textbox(*map(Inches, (x, y, w, h)))
        sh.text = value
        sh.name = 'Revenue diagram: ' + value.split('\n')[0]
        style(sh, size, color, bold, align)
        for p in sh.text_frame.paragraphs:
            p.space_after = Pt(0)
            p.line_spacing = 1.1
        return sh

    def arrow(x, y, w, right, color):
        sh = slide.shapes.add_shape(
            MSO_SHAPE.RIGHT_ARROW if right else MSO_SHAPE.LEFT_ARROW,
            *map(Inches, (x, y, w, .16)))
        sh.name = 'Revenue diagram: payment to operator' if color == GREEN else 'Revenue diagram: value to customer'
        sh.fill.solid();sh.fill.fore_color.rgb = RGBColor.from_string(color)
        sh.line.fill.background()
        sh.adjustments[0] = .28
        sh.adjustments[1] = .25

    # Broad open columns flank one quiet brand panel. Payment and benefit flows
    # have opposing native arrows; all labels remain native editable text.
    panel(slide,4.85,2.10,3.63,4.12,GREEN,True)
    logo=slide.shapes.add_picture(str(kit/'02_Logos/voltoshare-logo-white.png'),
                                 Inches(5.32),Inches(2.61),width=Inches(2.69))
    logo.name='Revenue diagram: supplied VoltoShare logo'
    label('Betreiber & Plattform',5.10,3.43,3.13,.38,18,WHITE,False,PP_ALIGN.CENTER)
    panel(slide,5.34,4.03,2.65,.012,'748178')
    label('Hardware & Software',5.10,4.41,3.13,.38,18,WHITE,False,PP_ALIGN.CENTER)
    label('Wartung & Support',5.10,5.04,3.13,.38,18,WHITE,False,PP_ALIGN.CENTER)

    label('Vermieter',.65,2.10,3.83,.43,25,GREEN,True)
    label('Infrastruktur & Mieteinnahmen',.65,2.63,3.83,.30,14,MUTED)
    label('Abo / Monatliche Grundgebühr',.65,3.16,3.83,.35,16,INK,True)
    label('Infrastruktur & Plattform,\npro Wohnung',.65,3.57,3.83,.49,14,MUTED)
    arrow(.65,4.17,4.02,True,GREEN)
    arrow(.65,4.70,4.02,False,MUTED)
    label('Zusätzliche Mieteinnahmen',.65,5.04,3.83,.35,16,INK,True)
    label('Wertschöpfung,\n(0/geringe Investition)',.65,5.48,3.83,.56,14,MUTED)

    label('Bewohner',8.85,2.10,3.83,.43,25,GREEN,True)
    label('Laden & Nutzung',8.85,2.63,3.83,.30,14,MUTED)
    label('Zahlung Strombezug',8.85,3.16,3.83,.35,16,INK,True)
    label('Dynamischer Tarif\n+ kleiner Aufschlag',8.85,3.57,3.83,.49,14,MUTED)
    arrow(8.66,4.17,4.02,False,GREEN)
    arrow(8.66,4.70,4.02,True,MUTED)
    label('Zugang zu Ladeinfrastruktur',8.85,5.04,3.83,.35,16,INK,True)
    label('Laden ohne eigene Wallbox,\nkein Kauf',8.85,5.48,3.83,.56,14,MUTED)
