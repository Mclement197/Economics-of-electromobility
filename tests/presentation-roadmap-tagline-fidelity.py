#!/usr/bin/env python3
"""Independent preservation gate for the 7 December Roadmap Phase 2 fix.

No implementation imports. --root selects the artifact root (website-src,
build/website or sites/website); BASELINE selects the frozen pre-edit release.
"""
import argparse
from collections import Counter
from copy import deepcopy
import hashlib
import json
import os
from pathlib import Path
import posixpath
import subprocess
import xml.etree.ElementTree as ET

from pptx import Presentation
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

ROOT = Path(__file__).resolve().parents[1]
BASE_SHA = '785910e4d9dadc4ab2ead47d9e5165f6ca297338491040e17ba52f71ff51e70f'
PAGE = 16
NUMBER = 14
EXPECTED = {
    37: 'Phase 2  |  Weiterentwicklung des Produktes',
    38: 'Das «Airbnb» für private Ladestationen und Parkplätze',
}
NS = {'p': 'http://schemas.openxmlformats.org/presentationml/2006/main',
      'a': 'http://schemas.openxmlformats.org/drawingml/2006/main',
      'r': 'http://schemas.openxmlformats.org/officeDocument/2006/relationships'}
checks = 0


def eq(actual, expected, label):
    global checks
    assert actual == expected, (label, actual, expected)
    checks += 1


def digest(data):
    return hashlib.sha256(data).hexdigest()


def order(package):
    rels = ET.fromstring(package.read('ppt/_rels/presentation.xml.rels'))
    targets = {r.get('Id'): posixpath.normpath(posixpath.join('ppt', r.get('Target'))).lstrip('/') for r in rels}
    tree = ET.fromstring(package.read('ppt/presentation.xml'))
    return [targets[n.get('{' + NS['r'] + '}id')] for n in tree.findall('p:sldIdLst/p:sldId', NS)]


def masked(slide):
    tree = deepcopy(slide.element)
    shapes = tree.find('p:cSld/p:spTree', NS)
    for element in list(shapes):
        props = element.find('.//p:cNvPr', NS)
        if props is not None and int(props.get('id')) in EXPECTED:
            shapes.remove(element)
    return ET.tostring(tree)


def walk(shapes):
    for shape in shapes:
        if shape.shape_type == 6:
            yield from walk(shape.shapes)
        else:
            yield shape


def transcript(slide):
    result = []
    for shape in walk(slide.shapes):
        if shape.has_text_frame and shape.text.strip(): result.append(shape.text)
        if shape.has_table:
            result.extend(' · '.join(c.text for c in row.cells) for row in shape.table.rows)
    return result


def main():
    from zipfile import ZipFile
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=ROOT / 'website-src')
    parser.add_argument('--baseline', type=Path, default=Path(os.environ.get('BASELINE',
        str(Path.home() / '.local/state/voltoshare/roadmap-tagline-baseline-2026-12-07'))))
    args = parser.parse_args()
    original = args.baseline / 'VoltoShare-Praesentation.pptx'
    final = args.root / 'downloads/VoltoShare-Praesentation.pptx'
    eq(digest(original.read_bytes()), BASE_SHA, 'frozen latest verified deck')
    before, after = Presentation(original), Presentation(final)
    eq(len(after.slides), 18, '18 native pages retained')
    eq((after.slide_width, after.slide_height), (before.slide_width, before.slide_height), 'unchanged dimensions')
    with ZipFile(original) as a, ZipFile(final) as b:
        eq(set(a.namelist()), set(b.namelist()), 'no package part added/removed')
        parts = order(a)
        eq(order(b), parts, 'unchanged ordered slide parts')
        eq(parts[PAGE - 1], 'ppt/slides/slide16.xml', 'Roadmap native page mapping')
        changed = [name for name in a.namelist() if a.read(name) != b.read(name)]
        eq(changed, [parts[PAGE - 1]], 'only Roadmap slide payload changes, including no note/metadata/media changes')
    oldslide, newslide = before.slides[PAGE - 1], after.slides[PAGE - 1]
    eq(newslide.has_notes_slide, oldslide.has_notes_slide, 'note presence unchanged')
    eq(masked(newslide), masked(oldslide), 'every non-target shape and slide property unchanged')
    old = {s.shape_id: s for s in oldslide.shapes}
    new = {s.shape_id: s for s in newslide.shapes}
    eq(set(new), set(old), 'all editable shapes retained')
    for sid, value in EXPECTED.items():
        s = new[sid]
        eq(s.text, value, f'shape {sid}: exact authorized wording')
        eq((s.top, s.height), tuple(map(Inches, (4.635, .29))), f'shape {sid}: common vertical geometry')
        eq(s.text_frame.word_wrap, False, f'shape {sid}: single-line label')
        eq(s.text_frame.vertical_anchor, MSO_ANCHOR.MIDDLE, f'shape {sid}: centred in box')
        eq((s.text_frame.margin_top, s.text_frame.margin_bottom, s.text_frame.margin_left, s.text_frame.margin_right), (0, 0, 0, 0), f'shape {sid}: consistent padding')
        for p in s.text_frame.paragraphs:
            eq(p.alignment, PP_ALIGN.LEFT, f'shape {sid}: left alignment')
            eq((p.space_before, p.space_after), (Pt(0), Pt(0)), f'shape {sid}: no paragraph offsets')
            for r in p.runs:
                if r.text:
                    eq(r.font.name, 'Liberation Sans', f'shape {sid}: existing typeface')
                    eq(r.font.size, Pt(14 if sid == 37 else 12.5), f'shape {sid}: existing size')
    eq((new[37].left, new[37].width), (old[37].left, old[37].width), 'phase heading column retained')
    eq((new[38].left, new[38].width), (new[36].left, new[36].width), 'phase captions share column and right edge')
    expected = [EXPECTED.get(s.shape_id, s.text) for s in oldslide.shapes if s.has_text_frame]
    eq(Counter(s.text for s in newslide.shapes if s.has_text_frame), Counter(expected), 'exact text changes only')
    pdf = final.with_suffix('.pdf')
    info = subprocess.check_output(['pdfinfo', str(pdf)], text=True)
    eq(next(l.split(':', 1)[1].strip() for l in info.splitlines() if l.startswith('Pages:')), '18', '18 PDF pages')
    text = subprocess.check_output(['pdftotext', '-raw', '-f', str(PAGE), '-l', str(PAGE), str(pdf), '-'], text=True)
    for value in EXPECTED.values(): eq(' '.join(value.split()) in ' '.join(text.split()), True, 'updated phrase present intact in PDF')
    manifest = json.loads((args.root / 'presentation-data.json').read_text())
    baseline = json.loads((args.baseline / 'presentation-data.json').read_text())
    revision = digest(final.read_bytes())[:12]
    eq(manifest['revision'], revision, 'export cache revision matches PPTX')
    eq(set(manifest), set(baseline), 'manifest top-level schema unchanged')
    for key in manifest:
        if key not in ('revision', 'slides', 'supplementPages'): eq(manifest[key], baseline[key], f'manifest {key} unchanged')
    for group in ('slides', 'supplementPages'):
        eq(len(manifest[group]), len(baseline[group]), f'{group} count unchanged')
        for prev, item in zip(baseline[group], manifest[group]):
            expected_item = dict(prev)
            expected_item['image'] = prev['image'].split('?')[0] + '?v=' + revision
            if item['pdfPage'] == PAGE:
                eq((item['number'], item['sourceNumber'], item['title']), (NUMBER, 8, 'Roadmap'), 'Roadmap mapping')
                expected_item['text'] = [EXPECTED.get(s.shape_id, s.text) for s in oldslide.shapes if s.has_text_frame and s.text.strip()]
            eq(item, expected_item, f'page {item["pdfPage"]}: only approved text/cache changes')
            eq(item['text'], transcript(after.slides[item['pdfPage'] - 1]), f'page {item["pdfPage"]}: accessible transcript')
    for ext in ('png', 'svg'):
        a = {p.name: p for p in (args.baseline / 'slides').glob('*.' + ext)}
        b = {p.name: p for p in (args.root / 'assets/slides').glob('*.' + ext)}
        eq(set(a), set(b), f'{ext}: identical artwork set')
        eq(len(b), 18, f'{ext}: 18 exported pages')
        for name in a:
            eq(a[name].read_bytes() == b[name].read_bytes(), name != 'slide-14.' + ext, f'{name}: only Roadmap artwork changes')
    print(f'PASS {checks} Roadmap tagline fidelity checks: only shapes 37/38, exact text, unchanged rest of deck, matching exports.')


if __name__ == '__main__': main()
