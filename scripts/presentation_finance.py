"""Editable three-page Cham financial snapshot from the shared browser model.

The main page is slide 13. The assumptions/calculation pages have no page
number and are export supplements, not extra browser presentation steps.
"""
import json
import math
import subprocess
from pathlib import Path

from pptx.chart.data import CategoryChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import XL_CHART_TYPE, XL_TICK_LABEL_POSITION, XL_TICK_MARK
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.oxml.xmlchemy import OxmlElement
from pptx.util import Inches, Pt

ROOT = Path(__file__).resolve().parents[1]
COLORS = {'green': '28563B', 'ink': '1E2023', 'muted': '58615C',
          'white': 'FFFFFF', 'tint': 'EAF0EB', 'line': 'D9DFD9'}


def finance_snapshot():
    """No duplicated formulae or manually maintained monetary assumptions."""
    code = """
import {calculateFinance,sensitivity,FINANCE_VISIBLE_FIELDS,FINANCE_QUICK_FIELDS,financeAnnualRows} from './website-src/finance-model.mjs';
const result=calculateFinance({preset:'cham'});
console.log(JSON.stringify({result,groups:FINANCE_VISIBLE_FIELDS.cham,
 quick:FINANCE_QUICK_FIELDS.cham,annual:financeAnnualRows(result),
 sensitivity:sensitivity(result.state).map(x=>({fee:x.value,cash:x.annualCash,payback:x.payback}))}));
"""
    return json.loads(subprocess.check_output(['node', '--input-type=module', '-e', code], cwd=ROOT, text=True))


def _rgb(value):
    return RGBColor.from_string(COLORS.get(value, value))


def _number(value, decimals=0):
    return f'{value:,.{decimals}f}'.replace(',', '’')


def _field_value(field):
    value = field['value']
    if field.get('options'):
        return next(label for key, label in field['options'] if key == value)
    decimals = 0 if float(value).is_integer() else min(2, len(str(value).split('.')[-1]))
    unit = field.get('unit', '')
    return f'{_number(value, decimals)} {unit}'.strip()


def _box(slide, x, y, w, h, color='tint'):
    shape = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    shape.fill.solid(); shape.fill.fore_color.rgb = _rgb(color)
    shape.line.fill.background()
    for effect in shape.element.xpath('.//a:effectRef'): effect.set('idx','0')
    shape.element.spPr.append(OxmlElement('a:effectLst'))
    return shape


def _text(slide, value, x, y, w, h, size=18, bold=False, color='ink', align=PP_ALIGN.LEFT):
    shape = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = shape.text_frame
    tf.clear(); tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    for i, line in enumerate(str(value).split('\n')):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.text = line; p.alignment = align; p.space_before = Pt(0); p.space_after = Pt(0); p.line_spacing = 1.0
        p.font.name = 'Liberation Sans'; p.font.size = Pt(size); p.font.bold = bold; p.font.color.rgb = _rgb(color)
    return shape


def _page(prs, title, subtitle, number=None):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    # Imported source masters may contain branding/page placeholders. The new
    # pages have their own explicitly named native content and no master art.
    for shape in list(slide.shapes):
        element = shape.element; element.getparent().remove(element)
    slide._element.set('showMasterSp', '0')
    slide.background.fill.solid(); slide.background.fill.fore_color.rgb = _rgb('white')
    # Impress may still paint slide-layout artwork with showMasterSp=0.
    # An opaque native backing covers inherited template logos and stripes.
    _box(slide, 0, 0, prs.slide_width / 914400, prs.slide_height / 914400, 'white')
    _box(slide, .65, .30, .55, .045, 'green')
    _text(slide, title, .65, .55, 12.03, .72, 36, True)
    _text(slide, subtitle, .67, 1.40, 11.98, .30, 14, False, 'muted')
    _box(slide, .65, 6.99, 12.03, .009, 'line')
    _text(slide, 'VoltoShare · Cham/Papieri · Basisszenario', .65, 7.05, 8.8, .20, 9.5, False, 'muted')
    slide.shapes.add_picture(str(ROOT/'design/brand-kit/02_Logos/voltoshare-logo-navigation.png'), Inches(10.15), Inches(7.01), width=Inches(1.55))
    if number is not None:
        label = _text(slide, str(number), 12.13, 7.02, .55, .27, 12, True, 'green', PP_ALIGN.RIGHT)
        label.name = 'Presentation page number'
    slide.notes_slide.notes_text_frame.text = (
        'VoltoShare: bereitgestellter Profitrechner, Cham/Papieri. '
        'Deterministische Basiswerte aus website-src/finance-model.mjs. '
        'Modellszenario, keine Offerte oder Prognosegarantie. Alle Beträge exkl. MwSt. '
        'Konstante Jahreswerte, ohne Steuern, Finanzierung, Inflation oder Ersatzinvestitionen. '
        '270 × 70 % × 12 % = 22.68 erwartete EV-Haushalte; Planungsfall 24 Haushalte in sechs Vierergruppen. '
        'CHF 55 Abo und CHF 60 Mehrmiete nur je Haushalt mit Ladezugang. CHF 1950 Installation inkl. Hardware und Kabel. '
        'Externe Ladevergleichsannahme: 50 Rp./kWh, keine aktuelle Offerte.'
    )
    return slide


def _table(slide, headers, rows, x, y, widths, row_height=.30, font_size=14, emphasis=()):
    """Native editable table with open horizontal ledger rules."""
    table = slide.shapes.add_table(len(rows)+1, len(headers), Inches(x), Inches(y), Inches(sum(widths)), Inches(row_height*(len(rows)+1))).table
    table.first_row = False; table.horz_banding = False
    for j, width in enumerate(widths): table.columns[j].width = Inches(width)
    for i, values in enumerate([headers, *rows]):
        table.rows[i].height = Inches(row_height)
        strong = i == 0 or (i > 0 and i-1 in emphasis)
        for j, value in enumerate(values):
            cell = table.cell(i,j); cell.text = str(value)
            cell.margin_left = Inches(.08); cell.margin_right = Inches(.08)
            cell.margin_top = Inches(.035); cell.margin_bottom = Inches(.025)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            cell.fill.solid(); cell.fill.fore_color.rgb = _rgb('tint' if strong else 'white')
            for p in cell.text_frame.paragraphs:
                p.font.name = 'Liberation Sans'; p.font.size = Pt(font_size); p.font.bold = strong
                p.font.color.rgb = _rgb('green' if strong else 'ink')
                p.alignment = PP_ALIGN.LEFT if j == 0 else PP_ALIGN.RIGHT
                p.space_before = Pt(0); p.space_after = Pt(0); p.line_spacing = 1.0
            tcpr = cell._tc.get_or_add_tcPr()
            for tag in ['lnL', 'lnR', 'lnT', 'lnB']:
                for existing in tcpr.findall('{http://schemas.openxmlformats.org/drawingml/2006/main}'+tag): tcpr.remove(existing)
                border = OxmlElement('a:'+tag); border.set('w', '6350')
                if tag == 'lnB':
                    solid = OxmlElement('a:solidFill'); color = OxmlElement('a:srgbClr'); color.set('val', COLORS['line']); solid.append(color); border.append(solid)
                else: border.append(OxmlElement('a:noFill'))
                tcpr.append(border)
    return table


def _cash_chart(slide, result):
    data = CategoryChartData(); data.categories = [str(p['year']) for p in result['cashflow']]
    data.add_series('Papieri · Basiswerte', [p['value'] for p in result['cashflow']])
    chart = slide.shapes.add_chart(XL_CHART_TYPE.LINE, Inches(.70), Inches(3.28), Inches(11.95), Inches(2.30), data).chart
    chart.has_title = False; chart.has_legend = False
    chart.chart_style = 13
    chart.font.name = 'Liberation Sans'; chart.font.size = Pt(12)
    series = chart.series[0]; series.format.line.color.rgb = _rgb('green'); series.format.line.width = Pt(3)
    va = chart.value_axis; va.minimum_scale = -20000; va.maximum_scale = math.ceil(max(r['value'] for r in result['cashflow'])/50000)*50000; va.major_unit = 50000
    va.tick_labels.number_format = '#,##0'; va.tick_labels.font.name = 'Liberation Sans'; va.tick_labels.font.size = Pt(12)
    va.major_tick_mark = XL_TICK_MARK.NONE; va.minor_tick_mark = XL_TICK_MARK.NONE
    va.has_major_gridlines = True; va.major_gridlines.format.line.color.rgb = _rgb('line'); va.major_gridlines.format.line.width = Pt(.7)
    ca = chart.category_axis; ca.tick_labels.font.name = 'Liberation Sans'; ca.tick_labels.font.size = Pt(12)
    ca.major_tick_mark = XL_TICK_MARK.NONE; ca.minor_tick_mark = XL_TICK_MARK.NONE
    ca.tick_label_position = XL_TICK_LABEL_POSITION.LOW
    ca.format.line.color.rgb = _rgb('line')
    _text(slide, 'Jahre seit Installation', 8.6, 5.49, 4.03, .20, 10.5, False, 'muted', PP_ALIGN.RIGHT)
    return chart


def add_finance_slides(prs):
    snapshot = finance_snapshot(); m = snapshot['result']; p = m['state']['values']
    fields = {f['key']: f for group in snapshot['groups'] for f in group['fields']}
    slide = _page(prs, 'Wirtschaftlichkeit im Case Papieri', f"Cham/Papieri · {p['flats']} Wohnungen · {m['evs']} E-Auto-Haushalte · {m['chargers']} geteilte Wallboxen", 13)
    for j, (label, value, note) in enumerate([
        ('Investition', f"CHF {_number(m['investment'])}", 'Einmalig, Jahr 0'),
        ('Cash-Überschuss / Jahr', f"CHF {_number(m['annualCash'])}", 'Vor Abschreibung, Steuern und Zinsen'),
        ('Amortisation', f"{_number(m['payback'],1)} Jahre", 'Einfach, nicht abgezinst')]):
        x=.65+j*4.08; primary=j==1
        _box(slide,x,1.98,3.87,1.01,'green' if primary else 'tint')
        _text(slide,label,x+.20,2.12,3.47,.22,13,False,'white' if primary else 'ink')
        _text(slide,value,x+.20,2.40,3.47,.41,29,True,'white' if primary else 'green')
    _text(slide,'Kumulierter Cashflow · CHF',.72,3.12,6.5,.27,16,True)
    _text(slide,f"Nach {m['horizon']} Jahren: CHF {_number(m['cashflow'][-1]['value'])}",7.10,3.12,5.5,.27,16,True,'green',PP_ALIGN.RIGHT)
    _cash_chart(slide,m)
    for j,key in enumerate(snapshot['quick']):
        f=fields[key];x=.65+j*3.06
        table=_table(slide,[f['label']],[[_field_value(f)]],x,5.88,[2.85],.35,12.3)
        for row in table.rows:
            cell=row.cells[0];cell.fill.fore_color.rgb=_rgb('tint')
            cell.margin_left=cell.margin_right=Inches(.13)
        table.cell(0,0).text_frame.paragraphs[0].font.size=Pt(10.8 if len(f['label'])>29 else 12.3)
        table.cell(0,0).text_frame.paragraphs[0].font.bold=False
        table.cell(0,0).text_frame.paragraphs[0].font.color.rgb=_rgb('ink')
        table.cell(1,0).text_frame.paragraphs[0].font.size=Pt(17.5)
        table.cell(1,0).text_frame.paragraphs[0].font.bold=True
        table.cell(1,0).text_frame.paragraphs[0].font.color.rgb=_rgb('green')
    _text(slide,'Papieri-Planungsfall: 24 Ladehaushalte · Abo CHF 55 je Haushalt · exkl. MwSt. · konstante Jahreswerte, ohne Finanzierung/Ersatz',.65,6.72,12.03,.20,10.3,False,'muted')

    assumptions=_page(prs,'Finanzen: Weitere Annahmen','Cham/Papieri · Basiswerte für Liegenschaft, Nutzung, Preise und Betrieb')
    # Same groups and field ordering as the browser's “Weitere Annahmen”.
    groups=[{**g,'fields':[f for f in g['fields'] if f['key'] not in snapshot['quick']]} for g in snapshot['groups']]
    for column, selected in enumerate([groups[:3], groups[3:]]):
        x=.65+column*6.18;rows=[];group_rows=[]
        for group in selected:
            group_rows.append(len(rows)); rows.append((group['title'],''))
            rows.extend((f['label'],_field_value(f)) for f in group['fields'])
        _table(assumptions,['Annahme','Basiswert'],rows,x,1.99,[3.75,2.10],min(.28,4.48/(len(rows)+1)),12.1,emphasis=group_rows)
    _text(assumptions,'270 × 70 % × 12 % = 22.68 erwartete EV-Haushalte; Planung auf 24 (6 × 4). CHF 1’950 je Box inkl. Hardware und Kabel: Teamannahme.',.65,6.72,12.03,.20,10.5,False,'muted')

    detail=_page(prs,'Finanzen: Berechnungsdetails','Cham/Papieri · Jahresrechnung, Entwicklung und Kapazität im Basisszenario')
    _text(detail,'Jahresrechnung',.65,1.96,4.75,.30,19,True,'green')
    annual=[(label,_number(value)) for label,value in snapshot['annual']]
    _table(detail,['Position','CHF / Jahr'],annual,.65,2.38,[3.64,1.31],.30,13.0,emphasis=(2,8,11))
    _text(detail,'Umsatz − laufende Kosten = Cash-Überschuss\nCash-Überschuss − Abschreibung = EBIT',.73,6.39,4.80,.43,11.2,False,'muted')

    _text(detail,'Cashflow',5.93,1.96,2.90,.30,19,True,'green')
    _table(detail,['Jahr','Kumuliert · CHF'],[(r['year'],_number(r['value'])) for r in m['cashflow']],5.93,2.38,[.74,2.16],.30,13.0,emphasis=(0,10))
    _text(detail,'− Investition + Jahr × Cash-Überschuss\nKonstante Basiswerte, nicht abgezinst',5.98,6.13,2.81,.58,11.0,False,'muted')

    _text(detail,'Sensitivität',9.16,1.96,3.52,.30,19,True,'green')
    _table(detail,['CHF / HH¹','Cash / Jahr','Jahre²'],[(str(r['fee']),_number(r['cash']),_number(r['payback'],1)) for r in snapshot['sensitivity']],9.16,2.38,[1.28,1.34,.90],.30,11.4,emphasis=(1,))
    _text(detail,'¹ Je Haushalt/Monat     ² Amortisation',9.22,3.63,3.40,.17,9.5,False,'muted')
    _text(detail,'Ladeslots & Nutzung',9.16,3.77,3.52,.27,17,True,'green')
    slots=[('Slots / volle Box / Woche',f"{m['slots']['booked']} von {m['slots']['available']}"),('Energie / Slot',f"{_number(m['slots']['kwhPerSlot'],2)} kWh"),('Ladezeit / Slot',f"{_number(m['slots']['hoursNeeded'],1)} h")]
    _table(detail,['Rechenwert','Basis'],slots,9.16,4.13,[2.29,1.23],.29,11.8)
    _text(detail,f"Monat / Partei · {_number(m['tenant']['monthlyKwh'],1)} kWh",9.16,5.49,3.52,.27,15.3,True,'green')
    _table(detail,['Angebot','CHF'],[('VoltoShare, geteilte Box',_number(m['tenant']['volto'],2)),('Externes AC-Laden',_number(m['tenant']['public'],2))],9.16,5.86,[2.45,1.07],.28,11.4)
    _text(detail,'VoltoShare inkl. CHF 60 Mehrmiete + Strom; extern 50 Rp./kWh (Annahme, keine Offerte). Exkl. MwSt.; kein garantierter Preisvorteil.',.65,6.82,12.03,.16,9.2,False,'muted')
    return [slide, assumptions, detail]


if __name__=='__main__':
    from pptx import Presentation
    import sys
    presentation=Presentation();presentation.slide_width=Inches(13.333333);presentation.slide_height=Inches(7.5)
    add_finance_slides(presentation)
    presentation.save(sys.argv[1] if len(sys.argv)>1 else '/tmp/voltoshare-finance-preview.pptx')
