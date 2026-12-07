"""7 December 2026: PDF pages 5–7 in the existing VoltoShare visual system.

Mapping is source PDF page = displayed number = native page (5, 6, 7).
Apply to the latest verified deck; never replay historical design passes for
this scoped update. All other slides and the Papieri financial model stay as-is.
"""
from pptx.util import Inches
from pptx.enum.text import PP_ALIGN
from presentation_design_refresh import panel, style, GREEN, INK, MUTED, WHITE, TINT

CONTENT_UPDATE = {
    'date': '2026-12-07',
    'sourceType': 'pdf',
    'sourceSha256': '18d9c328790eafb25a76c106a97d35cfe824e9819ab5d029876b0ad4704ebac8',
    'sourcePdfPages': [5, 6, 7],
    'displayedSlides': [5, 6, 7],
    'pdfPages': [5, 6, 7],
}


def text(slide, value, x, y, w, h, size=18, color=INK, bold=False,
         align=PP_ALIGN.LEFT):
    shape = slide.shapes.add_textbox(*map(Inches, (x, y, w, h)))
    shape.name = 'Market update · ' + value.splitlines()[0][:55]
    shape.text = value
    style(shape, size, color, bold, align)
    return shape


def reset(slide, title, subtitle):
    for shape in list(slide.shapes):
        if shape.name in ('Presentation title', 'Presentation subtitle'):
            # Retain accepted geometry and formatting, replacing only wording.
            value = title if shape.name == 'Presentation title' else subtitle
            runs = shape.text_frame.paragraphs[0].runs
            runs[0].text = value
            for run in runs[1:]:
                run.text = ''
        elif Inches(1.75) <= shape.top < Inches(6.95):
            shape.element.getparent().remove(shape.element)


def apply(prs):
    s = prs.slides[4]
    reset(s, 'Markt: Testgebiet Kanton Zug',
          'Daten als Grundlage für die Auswahl des Testmarktes')
    metrics = [
        ('134’977', 'Einwohner im Kanton Zug\n(Ende 2025, provisorisch)'),
        ('62’454', 'Wohnungen im Kanton Zug\n(2024)'),
        ('64 %', 'der Bevölkerung wohnt zur\nMiete, rund 40’000\nMietwohnungen (Schätzung)'),
        ('81’875', 'Personenwagen im Kanton\nZug (Sept. 2025)'),
    ]
    for i, (value, label) in enumerate(metrics):
        x = .65 + i * 3.08
        panel(s, x, 2.0, 2.79, 2.0, GREEN if i == 0 else WHITE, True)
        text(s, value, x+.20, 2.18, 2.39, .56, 31, WHITE if i == 0 else GREEN, True)
        text(s, label.replace('\n', '\v'), x+.20, 2.88, 2.39, .90, 14, WHITE if i == 0 else MUTED)
    text(s, 'Warum der Kanton Zug als Testgebiet?', .65, 4.16, 12.03, .46, 25, INK, True)
    for y, value in zip((4.89, 5.37, 5.85), [
        '• Kaum Leerstand (0.4 %): Abo-Risiko für Vermieter minimal',
        '• Höchster E-Auto-Anteil der Schweiz: rund 12 % statt 5.5 %',
        '• Tiefer Strompreis: rund 21 Rp./kWh',
    ]):
        text(s, value, .65, y, 12.03, .40, 20)
    text(s, 'Quellen: Kanton Zug, Strassenverkehrsamt Zug, siehe Anhang. Rund 40’000 = 62’454 × 64.1 % (eigene Schätzung, Mietanteil gilt für Personen).',
         .65, 6.62, 12.03, .29, 10, MUTED)

    s = prs.slides[5]
    reset(s, 'Markt: Elektromobilität wächst', 'Der Kanton Zug ist der Schweiz voraus')
    text(s, 'Anteil reiner E-Autos', .65, 2.04, 7.00, .43, 24, INK, True)
    for i, (label, value) in enumerate([
        ('Fahrzeugbestand, Schweiz', '5.5 %'),
        ('Fahrzeugbestand, Kanton Zug', '≈ 12 %'),
        ('Neuzulassungen 2025, Schweiz', '≈ 23 %'),
        ('Steckerfahrzeuge an Neuzulassungen 2025, Schweiz', '33.9 %'),
    ]):
        y = 2.72 + i * .80
        panel(s, .65, y, 7.00, .68, TINT if i == 1 else WHITE, True)
        text(s, label, .87, y+(.06 if i == 3 else .14), 5.05, .56, 17, MUTED)
        text(s, value, 6.04, y+.11, 1.39, .43, 24, GREEN, True, PP_ALIGN.RIGHT)
    text(s, 'Steckerfahrzeuge = reine E-Autos und Plug-in-Hybride',
         .65, 6.01, 7.00, .35, 13, MUTED)
    panel(s, 7.97, 2.0, 4.71, 1.88, GREEN, True)
    text(s, '≈ 9’800', 8.21, 2.21, 4.23, .63, 36, WHITE, True)
    text(s, 'E-Autos fahren im Kanton Zug (rund 12 % von 81’875 Personenwagen)',
         8.21, 2.98, 4.23, .67, 18, WHITE)
    panel(s, 7.97, 4.10, 4.71, 2.26, WHITE, True)
    text(s, 'WWZ', 8.21, 4.30, 4.23, .48, 27, GREEN, True)
    text(s, 'Bietet mit «readyhome L» bereits (individuelle) Ladelösungen für Mehrfamilienhäuser an → möglicher strategischer Partner.',
         8.21, 4.97, 4.23, 1.13, 18)
    text(s, 'Quellen: Energie Reporter via Südostschweiz, BFS/ASTRA, Kanton Zug, WWZ (siehe Anhang). 9’800 = 12 % × 81’875 (eigene Rechnung).',
         .65, 6.62, 12.03, .29, 10, MUTED)

    s = prs.slides[6]
    reset(s, 'Markt: Potenzial im Kanton Zug', 'Vom Gesamtmarkt zum Ziel nach fünf Jahren')
    for i, (heading, count, detail, revenue) in enumerate([
        ('Gesamtmarkt', '≈ 40’000 Mietwohnungen', '62’454 Wohnungen × 64.1 % Mietanteil', '≈ CHF 12 Mio'),
        ('Erreichbarer Markt', '≈ 12’000 Wohnungen', 'Mehrfamilienhäuser ab 20 Wohnungen mit Garage (Annahme: 30 %)', '≈ CHF 3.6 Mio'),
    ]):
        y = 2.0 + i * 1.63
        panel(s, .65, y, 12.03, 1.43, GREEN if i == 0 else WHITE, True)
        color = WHITE if i == 0 else INK
        muted = WHITE if i == 0 else MUTED
        text(s, heading, .88, y+.13, 7.72, .31, 17, color, True)
        text(s, count, .88, y+.51, 7.72, .44, 25, color, True)
        text(s, detail, .88, y+1.05, 7.72, .29, 14, muted)
        text(s, 'Abo-Umsatz pro Jahr', 9.11, y+.17, 3.25, .30, 14, muted, align=PP_ALIGN.RIGHT)
        text(s, revenue, 9.11, y+.62, 3.25, .50, 26, color, True, PP_ALIGN.RIGHT)
    text(s, 'Annahmen', .65, 5.43, 2.10, .42, 23, GREEN, True)
    text(s, '• Abo CHF 25 pro Wohnung und Monat\n• Ab 20 Wohneinheiten 30 % Garagenanteil',
         3.05, 5.40, 9.63, .84, 19)
    text(s, 'Abo-Umsatz = Wohnungen × CHF 25 × 12 Monate. Annahmen sind Schätzungen des Teams, keine Statistik. Erweiterung auf die Deutschschweiz in Phase 2.',
         .65, 6.62, 12.03, .29, 10, MUTED)

    for index in (4, 5, 6):
        slide = prs.slides[index]
        words = [sh.text for sh in slide.shapes if sh.has_text_frame and sh.text.strip()
                 and sh.name != 'Presentation page number' and sh.text != 'VoltoShare']
        slide.notes_slide.notes_text_frame.text = '\n'.join(words)
    return prs


def update_title_metadata(path, prs):
    """Update only the three changed entries in Office's cached title list."""
    from io import BytesIO
    from zipfile import ZipFile
    from lxml import etree
    buf = BytesIO()
    with ZipFile(path) as source, ZipFile(buf, 'w') as output:
        for item in source.infolist():
            payload = source.read(item.filename)
            if item.filename == 'docProps/app.xml':
                root = etree.fromstring(payload)
                entries = root.xpath('//*[local-name()="TitlesOfParts"]/*/*')
                for index in (4, 5, 6):
                    entries[index].text = prs.slides[index].shapes.title.text
                payload = etree.tostring(root, xml_declaration=True, encoding='UTF-8', standalone=True)
            output.writestr(item, payload)
    path.write_bytes(buf.getvalue())


if __name__ == '__main__':
    import argparse
    from pathlib import Path
    from pptx import Presentation
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    prs = apply(Presentation(args.source))
    prs.save(args.output)
    update_title_metadata(args.output, prs)
