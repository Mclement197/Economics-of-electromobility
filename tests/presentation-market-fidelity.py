#!/usr/bin/env python3
"""Independent source-content and preservation gate for market slides 5–7.

Run after the native export with the project Python environment. BASELINE may
point to the frozen pre-edit artifact directory; --root selects website-src,
build/website, sites/website or an exported-index equivalent. This test does
not import the implementation or replay any historical deck transformations.
"""
import argparse
from collections import Counter
from copy import deepcopy
import hashlib
import json
import os
from pathlib import Path
import posixpath
import re
import subprocess
import xml.etree.ElementTree as ET
from zipfile import ZipFile

from pptx import Presentation
from pptx.util import Inches

ROOT = Path(__file__).resolve().parents[1]
BASE_SHA = '2c52650966f899ed7d719e0159b575d8fefba4211ba16b9f1c40bef9f5b4bd65'
SOURCE_SHA = '18d9c328790eafb25a76c106a97d35cfe824e9819ab5d029876b0ad4704ebac8'
TARGETS = {5, 6, 7}
NS = {
    'p': 'http://schemas.openxmlformats.org/presentationml/2006/main',
    'a': 'http://schemas.openxmlformats.org/drawingml/2006/main',
    'r': 'http://schemas.openxmlformats.org/officeDocument/2006/relationships',
    'ep': 'http://schemas.openxmlformats.org/officeDocument/2006/extended-properties',
    'vt': 'http://schemas.openxmlformats.org/officeDocument/2006/docPropsVTypes',
}

# Transcribed independently from the supplied PDF's rendered pages 5–7.
# Preserve the population/apartments caveat, provisional dates, approximation
# signs, ambiguous garage assumption and both subscription-revenue tiers.
EXPECTED = {
    5: [
        'Markt: Testgebiet Kanton Zug',
        'Daten als Grundlage für die Auswahl des Testmarktes',
        '134’977', 'Einwohner im Kanton Zug (Ende 2025, provisorisch)',
        '62’454', 'Wohnungen im Kanton Zug (2024)',
        '64 %', 'der Bevölkerung wohnt zur Miete, rund 40’000 Mietwohnungen (Schätzung)',
        '81’875', 'Personenwagen im Kanton Zug (Sept. 2025)',
        'Warum der Kanton Zug als Testgebiet?',
        'Kaum Leerstand (0.4 %): Abo-Risiko für Vermieter minimal',
        'Höchster E-Auto-Anteil der Schweiz: rund 12 % statt 5.5 %',
        'Tiefer Strompreis: rund 21 Rp./kWh',
        'Quellen: Kanton Zug, Strassenverkehrsamt Zug, siehe Anhang. Rund 40’000 = 62’454 × 64.1 % (eigene Schätzung, Mietanteil gilt für Personen).',
    ],
    6: [
        'Markt: Elektromobilität wächst',
        'Der Kanton Zug ist der Schweiz voraus',
        'Anteil reiner E-Autos',
        'Fahrzeugbestand, Schweiz', '5.5 %',
        'Fahrzeugbestand, Kanton Zug', '≈ 12 %',
        'Neuzulassungen 2025, Schweiz', '≈ 23 %',
        'Steckerfahrzeuge an Neuzulassungen 2025, Schweiz', '33.9 %',
        'Steckerfahrzeuge = reine E-Autos und Plug-in-Hybride',
        '≈ 9’800',
        'E-Autos fahren im Kanton Zug (rund 12 % von 81’875 Personenwagen)',
        'WWZ',
        'Bietet mit «readyhome L» bereits (individuelle) Ladelösungen für Mehrfamilienhäuser an → möglicher strategischer Partner.',
        'Quellen: Energie Reporter via Südostschweiz, BFS/ASTRA, Kanton Zug, WWZ (siehe Anhang). 9’800 = 12 % × 81’875 (eigene Rechnung).',
    ],
    7: [
        'Markt: Potenzial im Kanton Zug',
        'Vom Gesamtmarkt zum Ziel nach fünf Jahren',
        'Gesamtmarkt', '≈ 40’000 Mietwohnungen',
        '62’454 Wohnungen × 64.1 % Mietanteil',
        'Abo-Umsatz pro Jahr', '≈ CHF 12 Mio',
        'Erreichbarer Markt', '≈ 12’000 Wohnungen',
        'Mehrfamilienhäuser ab 20 Wohnungen mit Garage (Annahme: 30 %)',
        'Abo-Umsatz pro Jahr', '≈ CHF 3.6 Mio',
        'Annahmen', 'Abo CHF 25 pro Wohnung und Monat',
        'Ab 20 Wohneinheiten 30 % Garagenanteil',
        'Abo-Umsatz = Wohnungen × CHF 25 × 12 Monate. Annahmen sind Schätzungen des Teams, keine Statistik. Erweiterung auf die Deutschschweiz in Phase 2.',
    ],
}

checks = 0


def eq(actual, expected, label):
    global checks
    assert actual == expected, (label, actual, expected)
    checks += 1


def digest(data):
    return hashlib.sha256(data).hexdigest()


def normal(value):
    return ' '.join(value.replace('•', ' ').split())


def words(value):
    return Counter(normal(value).split())


def walk(shapes):
    for shape in shapes:
        if shape.shape_type == 6:
            yield from walk(shape.shapes)
        else:
            yield shape


def transcript(slide):
    result = []
    for shape in walk(slide.shapes):
        if shape.has_text_frame and shape.text.strip():
            result.append(shape.text)
        if shape.has_table:
            result.extend(' · '.join(cell.text for cell in row.cells)
                          for row in shape.table.rows)
    return result


def content(slide):
    return [value for value in transcript(slide)
            if value != 'VoltoShare' and not value.strip().isdigit()]


def ordered_parts(package):
    rels = ET.fromstring(package.read('ppt/_rels/presentation.xml.rels'))
    targets = {rel.get('Id'): posixpath.normpath(posixpath.join('ppt', rel.get('Target'))).lstrip('/')
               for rel in rels}
    tree = ET.fromstring(package.read('ppt/presentation.xml'))
    return [targets[node.get('{' + NS['r'] + '}id')]
            for node in tree.findall('p:sldIdLst/p:sldId', NS)]


def note_part(package, slide_part):
    name = posixpath.join(posixpath.dirname(slide_part), '_rels',
                         posixpath.basename(slide_part) + '.rels')
    links = [rel for rel in ET.fromstring(package.read(name))
             if rel.get('Type') == NS['r'] + '/notesSlide']
    eq(len(links), 1, f'{slide_part}: one existing notes relationship')
    return posixpath.normpath(posixpath.join(posixpath.dirname(slide_part),
                                           links[0].get('Target'))).lstrip('/')


def chrome(slide):
    """Remove just editable body shapes; mask only title/subtitle wording."""
    tree = deepcopy(slide.element)
    shape_tree = tree.find('p:cSld/p:spTree', NS)
    removed = {shape.shape_id for shape in slide.shapes
               if Inches(1.75) <= shape.top < Inches(6.95)}
    for element in list(shape_tree):
        props = element.find('.//p:cNvPr', NS)
        if props is None:
            continue
        if int(props.get('id')) in removed:
            shape_tree.remove(element)
        elif props.get('name') in ('Presentation title', 'Presentation subtitle'):
            for text in element.findall('.//a:t', NS):
                text.text = '[authorized wording]'
    return ET.tostring(tree)


def verify_text(slide_number, value, label):
    expected = ' '.join(EXPECTED[slide_number])
    eq(words(value), words(expected), f'{label}: exact content token inventory')
    for phrase in EXPECTED[slide_number]:
        eq(normal(phrase) in normal(value), True, f'{label}: intact phrase {phrase}')


def pdf_text(path, page):
    return subprocess.check_output(['pdftotext', '-raw', '-f', str(page), '-l', str(page),
                                    str(path), '-'], text=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--baseline', type=Path,
                        default=Path(os.environ.get('BASELINE', str(Path.home() /
                                     '.local/state/voltoshare/market-baseline-2026-12-07'))))
    parser.add_argument('--root', type=Path, default=ROOT / 'website-src')
    args = parser.parse_args()
    baseline = args.baseline.expanduser()
    original = baseline / 'VoltoShare-Praesentation.pptx'
    final = args.root / 'downloads/VoltoShare-Praesentation.pptx'
    source = baseline / 'source.pdf'
    eq(digest(original.read_bytes()), BASE_SHA, 'frozen pre-edit deck identity')
    eq(digest(source.read_bytes()), SOURCE_SHA, 'user-supplied PDF identity')
    before, after = Presentation(original), Presentation(final)
    eq(len(before.slides), 18, 'baseline pages')
    eq(len(after.slides), 18, 'final pages')
    eq((after.slide_width, after.slide_height), (before.slide_width, before.slide_height),
       'unchanged presentation dimensions')

    with ZipFile(original) as oldzip, ZipFile(final) as newzip:
        oldparts, newparts = ordered_parts(oldzip), ordered_parts(newzip)
        eq(newparts, oldparts, 'all slide part names and sequence unchanged')
        eq(set(newzip.namelist()), set(oldzip.namelist()), 'no package part added or removed')
        allowed = {'docProps/app.xml'}
        for number in TARGETS:
            part = oldparts[number - 1]
            allowed.add(part)
            notes = note_part(oldzip, part)
            eq(note_part(newzip, part), notes, f'page {number}: notes part unchanged')
            allowed.add(notes)
            eq(oldzip.read(part) != newzip.read(part), True, f'page {number}: slide content changed')
            eq(oldzip.read(notes) != newzip.read(notes), True, f'page {number}: notes refreshed')
        for part in oldzip.namelist():
            if part not in allowed:
                eq(newzip.read(part), oldzip.read(part), f'byte-identical package payload: {part}')

        oldprops = ET.fromstring(oldzip.read('docProps/app.xml'))
        newprops = ET.fromstring(newzip.read('docProps/app.xml'))
        titles = oldprops.findall('ep:TitlesOfParts/vt:vector/vt:lpstr', NS)
        eq(len(titles), 18, 'application property title inventory')
        for number in TARGETS:
            titles[number - 1].text = EXPECTED[number][0]
        eq(ET.tostring(newprops), ET.tostring(oldprops),
           'application metadata differs only in titles of slides 5–7')

    for number in TARGETS:
        oldslide, newslide = before.slides[number - 1], after.slides[number - 1]
        eq(chrome(newslide), chrome(oldslide),
           f'page {number}: unchanged background/header/footer/logo/chrome and title styling')
        verify_text(number, ' '.join(content(newslide)), f'page {number}: editable PowerPoint')
        eq(any(shape.shape_type == 13 for shape in newslide.shapes),
           any(shape.shape_type == 13 for shape in oldslide.shapes),
           f'page {number}: no replacement with a flattened screenshot')
        verify_text(number, newslide.notes_slide.notes_text_frame.text, f'page {number}: updated notes')
        extracted = pdf_text(source, number)
        extracted = re.sub(r'^\s*PAGE\s*\|\s*$', '', extracted, flags=re.M)
        extracted = re.sub(r'^\s*VoltoShare\s+' + str(number) + r'\s*$', '', extracted, flags=re.M)
        verify_text(number, extracted, f'page {number}: fixture matches supplied PDF')
        exported = pdf_text(final.with_suffix('.pdf'), number)
        exported = re.sub(r'^\s*(?:VoltoShare\s+' + str(number) + r'|VoltoShare|' + str(number) + r')\s*$', '', exported, flags=re.M)
        verify_text(number, exported, f'page {number}: exported PDF')

    old_manifest = json.loads((baseline / 'presentation-data.json').read_text())
    manifest = json.loads((args.root / 'presentation-data.json').read_text())
    revision = digest(final.read_bytes())[:12]
    eq(manifest['revision'], revision, 'export revision matches final editable deck')
    eq(manifest['pdfPageCount'], 18, 'manifest native page count')
    eq(len(manifest['slides']), 16, 'manifest numbered slide count')
    eq(len(manifest['supplementPages']), 2, 'manifest finance supplement count')
    eq(set(manifest), set(old_manifest) | {'contentUpdates'},
       'only explicit narrow-update provenance added to manifest schema')
    for field, value in old_manifest.items():
        if field not in ('revision', 'sourceSha256', 'slides', 'supplementPages'):
            eq(manifest[field], value, f'unchanged manifest top-level {field}')
    eq(manifest['sourceSha256'], old_manifest['sourceSha256'],
       'original full-deck source provenance preserved')
    eq(manifest['contentUpdates'], [{
        'date': '2026-12-07', 'sourceType': 'pdf', 'sourceSha256': SOURCE_SHA,
        'sourcePdfPages': [5, 6, 7], 'displayedSlides': [5, 6, 7], 'pdfPages': [5, 6, 7],
    }], 'narrow-update provenance identifies exact supplied PDF and page mappings')
    for key in ('slides', 'supplementPages'):
        eq(len(manifest[key]), len(old_manifest[key]), f'{key}: unchanged length')
        for previous, page in zip(old_manifest[key], manifest[key]):
            number = page['number']
            native = page['pdfPage']
            eq(set(page), set(previous), f'page {native}: unchanged manifest schema')
            editable = {'image'} | ({'title', 'text', 'notes'} if number in TARGETS else set())
            for field in previous:
                if field not in editable:
                    eq(page[field], previous[field], f'page {native}: preserved manifest {field}')
            slide = after.slides[native - 1]
            eq(page['text'], transcript(slide), f'page {native}: accessible transcript matches PowerPoint')
            eq(page['notes'], slide.notes_slide.notes_text_frame.text,
               f'page {native}: accessible notes match PowerPoint')
            eq(page['image'], previous['image'].split('?')[0] + '?v=' + revision,
               f'page {native}: artwork uses current cache revision')
            if number in TARGETS:
                eq(page['title'], EXPECTED[number][0], f'page {number}: navigation title refreshed')

    info = subprocess.check_output(['pdfinfo', str(final.with_suffix('.pdf'))], text=True)
    eq(next(line.split(':', 1)[1].strip() for line in info.splitlines() if line.startswith('Pages:')),
       '18', 'PDF has exactly 18 export pages')
    for extension in ('png', 'svg'):
        originals = {p.name: p for p in (baseline / 'slides').glob('*.' + extension)}
        current = {p.name: p for p in (args.root / 'assets/slides').glob('*.' + extension)}
        eq(set(current), set(originals), f'{extension}: no artwork added, removed or renamed')
        eq(len(current), 18, f'{extension}: all 18 native pages represented')
        changed = {f'slide-{number:02d}.{extension}' for number in TARGETS}
        for name, path in originals.items():
            eq(digest(current[name].read_bytes()) == digest(path.read_bytes()), name not in changed,
               f'{name}: only artwork 5–7 changes')
    print(f'PASS {checks} market fidelity checks: exact supplied content on 5–7; '
          'all other slide/package payloads and artwork unchanged; PDF/PPTX/transcript synchronized.')


if __name__ == '__main__':
    main()
