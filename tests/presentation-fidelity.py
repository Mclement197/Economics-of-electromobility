#!/usr/bin/env python3
"""Check the revised presentation against the untouched full source PPTX.

Standard library only. Shape order/position, font styling and decorative logos
may change. Source text, pictures, chart data, notes and hidden flags may not,
except the explicitly authorized 28 November edits: remove four Bild labels,
replace template branding, remove source13, reorder Roadmap, renumber footers,
insert three Cham finance pages (only the main page is numbered), and add
consistent page labels to the cover and Q&A.
The browser transcript is independently extracted from source Office XML.
The two user-supplied portraits and five grey-background variants are authorized
additions, verified below; original photographs remain intact beneath the variants.
"""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import posixpath
import sys
import subprocess
import xml.etree.ElementTree as ET
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
SOURCE_ORDER = [1, 2, 3, 4, 5, 6, 7, 9, 10, 11, 12, 14, 15, 8, 16, 17]
# Independently specified user-authorized mapping: source, web number, PDF page.
SOURCE_MAPPING = [(source, i + 1 if i < 12 else i + 2, i + 1 if i < 12 else i + 4)
                  for i, source in enumerate(SOURCE_ORDER)]
NS = {
    'a': 'http://schemas.openxmlformats.org/drawingml/2006/main',
    'p': 'http://schemas.openxmlformats.org/presentationml/2006/main',
    'c': 'http://schemas.openxmlformats.org/drawingml/2006/chart',
    'r': 'http://schemas.openxmlformats.org/officeDocument/2006/relationships',
    'rel': 'http://schemas.openxmlformats.org/package/2006/relationships',
}


def values(node, path):
    return [e.text or '' for e in node.findall(path, NS)]


def textframe(node):
    """Office text semantics: paragraphs use LF, soft line breaks use VT."""
    result = []
    for paragraph in node.findall('a:p', NS):
        parts = []
        for child in paragraph:
            if child.tag == '{' + NS['a'] + '}br':
                parts.append('\v')
            else:
                parts.extend(values(child, './/a:t'))
        result.append(''.join(parts))
    return '\n'.join(result)


def replace_template_brand(root):
    for node in root.findall('.//a:t', NS):
        if node.text:
            node.text = ('VoltoShare' if node.text == 'Gruppe 1 - FlexRide'
                         else node.text.replace('FlexRide', 'VoltoShare'))


def apply_authorized_source_edits(root, source_number, web_number):
    """Apply only the exact requested exceptions before independent comparison."""
    replace_template_brand(root)
    if source_number == 8:
        root.set('show', '1')  # Moved Roadmap must play immediately before Q&A.
    for shape in root.findall('.//p:sp', NS):
        ph = shape.find('p:nvSpPr/p:nvPr/p:ph', NS)
        if ph is not None and ph.get('type') == 'sldNum':
            for node in shape.findall('.//a:t', NS):
                node.text = str(web_number)
        identity = shape.find('p:nvSpPr/p:cNvPr', NS)
        if source_number == 3 and identity is not None and identity.get('id') == '39':
            literals = shape.findall('.//a:t', NS)
            assert len(literals) == 1 and literals[0].text == 'XX-XXX-XXX'
            literals[0].text = '24-625-303'
        body = shape.find('p:txBody', NS)
        if source_number == 3 and body is not None and textframe(body) == 'Bild':
            for paragraph in body.findall('a:p', NS):
                body.remove(paragraph)
            ET.SubElement(body, '{' + NS['a'] + '}p')

    if source_number in (1, 16):
        # The alignment request explicitly adds missing cover/Q&A page labels.
        # No other copy or source object is authorized to change.
        shape = ET.SubElement(root.find('p:cSld/p:spTree', NS), '{' + NS['p'] + '}sp')
        body = ET.SubElement(shape, '{' + NS['p'] + '}txBody')
        paragraph = ET.SubElement(body, '{' + NS['a'] + '}p')
        run = ET.SubElement(paragraph, '{' + NS['a'] + '}r')
        ET.SubElement(run, '{' + NS['a'] + '}t').text = str(web_number)


class Package:
    def __init__(self, path):
        self.path = path
        self.zip = ZipFile(path)
        manifest = self.xml('ppt/presentation.xml')
        rels = self.rels('ppt/presentation.xml')
        self.slides = [rels[s.get('{' + NS['r'] + '}id')]
                       for s in manifest.findall('p:sldIdLst/p:sldId', NS)]

    def xml(self, path):
        return ET.fromstring(self.zip.read(path))

    def rels(self, path):
        dirname, basename = posixpath.split(path)
        relfile = posixpath.join(dirname, '_rels', basename + '.rels')
        if relfile not in self.zip.namelist():
            return {}
        return {r.get('Id'): posixpath.normpath(posixpath.join(dirname, r.get('Target')))
                for r in self.xml(relfile) if r.get('TargetMode') != 'External'}

    def read_slide(self, path, authorized=None):
        root = self.xml(path)
        if authorized:
            source_number, web_number = authorized
            apply_authorized_source_edits(root, source_number, web_number)
        rels = self.rels(path)
        charts = [self.xml(rels[c.get('{' + NS['r'] + '}id')])
                  for c in root.findall('.//c:chart', NS)]
        images = Counter(hashlib.sha256(self.zip.read(rels[blip.get('{' + NS['r'] + '}embed')])).hexdigest()
                         for pic in root.findall('.//p:pic', NS)
                         for blip in pic.findall('.//a:blip', NS)
                         if blip.get('{' + NS['r'] + '}embed'))
        notes = next((self.xml(target) for target in rels.values()
                      if '/notesSlides/' in target and target.endswith('.xml')), None)
        note_body = ''
        if notes is not None and authorized:
            replace_template_brand(notes)
        if notes is not None:
            for shape in notes.findall('.//p:sp', NS):
                ph = shape.find('p:nvSpPr/p:nvPr/p:ph', NS)
                if ph is not None and ph.get('type') == 'body':
                    tf = shape.find('p:txBody', NS)
                    note_body = textframe(tf) if tf is not None else ''
        texts = []

        def walk(tree):
            for shape in tree:
                if shape.tag == '{' + NS['p'] + '}grpSp':
                    yield from walk(shape)
                else:
                    yield shape

        for shape in walk(root.find('p:cSld/p:spTree', NS)):
            tf = shape.find('p:txBody', NS)
            if tf is not None:
                text = textframe(tf)
                if text.strip():
                    texts.append(text)
            for table in shape.findall('.//a:tbl', NS):
                texts.extend(' · '.join(textframe(cell.find('a:txBody', NS))
                                       for cell in row.findall('a:tc', NS))
                             for row in table.findall('a:tr', NS))
        return {
            'text_runs': Counter(values(root, './/a:t')),
            'paragraphs': Counter(textframe(tf) for tf in root.findall('.//p:txBody', NS) if textframe(tf).strip()),
            'images': images,
            'tables': [values(t, './/a:t') for t in root.findall('.//a:tbl', NS)],
            'chart_cache': [values(c, './/c:v') for c in charts],
            'chart_text': [values(c, './/a:t') for c in charts],
            'charts': [chart_model(c) for c in charts],
            'notes_runs': Counter(values(notes, './/a:t')) if notes is not None else Counter(),
            'notes': note_body,
            'text': texts,
            'hidden': root.get('show') == '0',
        }


def chart_model(chart):
    result = {'title': '', 'categories': [], 'series': []}
    title = chart.find('c:chart/c:title/c:tx/c:rich', NS)
    if title is not None:
        result['title'] = textframe(title)
    for i, series in enumerate(chart.findall('.//c:ser', NS)):
        tx = series.find('c:tx', NS)
        name = ''.join(values(tx, './/c:v')) if tx is not None else ''
        if i == 0:
            cat = series.find('c:cat', NS)
            result['categories'] = values(cat, './/c:pt/c:v') if cat is not None else []
        val = series.find('c:val', NS)
        result['series'].append({'name': name,
                                 'values': [float(v) for v in values(val, './/c:pt/c:v')] if val is not None else []})
    return result


def check_supplied_portraits(target, check):
    """Bind the two explicitly identified uploads to their correct team columns."""
    # Hashes of the unmodified JPEG uploads supplied by Mathis on 28 Nov 2026.
    portraits = [
        ('mathis-clement.jpg', 'Mathis Clement',
         '96649c0bb78573765432b7a1e95708867e9829ba12c32509bcc82af9e95e5a4b', 0.70),
        ('joel-frei.jpg', 'Joel Frei',
         'add0eefd1ec509ce47162f747e643b7f5cd7d13158dfa806d5ef81b57232953c', 8.08),
    ]
    pictures = []
    for number, path in enumerate(target.slides, 1):
        rels = target.rels(path)
        for pic in target.xml(path).findall('.//p:pic', NS):
            blip = pic.find('p:blipFill/a:blip', NS)
            embed = blip.get('{' + NS['r'] + '}embed') if blip is not None else None
            if embed:
                digest = hashlib.sha256(target.zip.read(rels[embed])).hexdigest()
                pictures.append((number, digest, pic))
    for filename, person, digest, x in portraits:
        original = ROOT / 'design/presentation-assets/team' / filename
        check(original.is_file(), f'{person}: original supplied portrait is missing')
        if original.is_file():
            check(hashlib.sha256(original.read_bytes()).hexdigest() == digest,
                  f'{person}: stored portrait is not the unmodified identified upload')
        matches = [(number, pic) for number, sha, pic in pictures if sha == digest]
        check(len(matches) == 1, f'{person}: portrait must be embedded exactly once in the deck')
        if not matches:
            continue
        number, pic = matches[0]
        check(number == 3, f'{person}: portrait belongs only on team slide 3')
        transform = pic.find('p:spPr/a:xfrm', NS)
        offset = transform.find('a:off', NS) if transform is not None else None
        extent = transform.find('a:ext', NS) if transform is not None else None
        expected = (x, 2.18, 2.10, 2.10)
        actual = tuple(int(node.get(attr, '-999')) if node is not None else -999
                       for node, attr in [(offset, 'x'), (offset, 'y'),
                                          (extent, 'cx'), (extent, 'cy')])
        check(all(abs(value - round(inches * 914400)) <= 2
                  for value, inches in zip(actual, expected)),
              f'{person}: portrait position/size does not match their team column')
        geometry = pic.find('p:spPr/a:prstGeom', NS)
        check(geometry is not None and geometry.get('prst') == 'ellipse',
              f'{person}: portrait is not a native circular frame')
        props = pic.find('p:nvPicPr/p:cNvPr', NS)
        check(props is not None and person.casefold() in props.get('descr', '').casefold(),
              f'{person}: supplied image lacks correct person-specific alt text')


def check_grey_portraits(target, check):
    """Keep the requested background variants visible over the correct originals."""
    team = ROOT / 'design/presentation-assets/team'
    manifest = team / 'grey-backgrounds.json'
    check(manifest.is_file(), 'Grey portrait provenance manifest is missing')
    if not manifest.is_file():
        return
    expected = [
        (0, 'Mathis Clement', 'mathis-clement-grey.png'),
        (1, 'Cyrill Gasser', 'cyrill-gasser-grey.png'),
        (2, 'Robin Vinzenz Gasser', 'robin-vinzenz-gasser-grey.png'),
        (3, 'Joel Frei', 'joel-frei-grey.png'),
        (4, 'Yannic David Schnell', 'yannic-david-schnell-grey.png'),
    ]
    portraits = json.loads(manifest.read_text()).get('portraits', [])
    actual = [(row.get('index'), row.get('person'), row.get('filename'))
              for row in portraits]
    check(len(actual) == 5 and set(actual) == set(expected),
          'Grey portrait manifest must bind exactly the five team members to their assets/columns')

    def bounds(pic):
        transform = pic.find('p:spPr/a:xfrm', NS)
        offset = transform.find('a:off', NS) if transform is not None else None
        extent = transform.find('a:ext', NS) if transform is not None else None
        return tuple(int(node.get(attr, '-999')) if node is not None else -999
                     for node, attr in [(offset, 'x'), (offset, 'y'),
                                        (extent, 'cx'), (extent, 'cy')])

    pictures = []
    for number, path in enumerate(target.slides, 1):
        rels = target.rels(path)
        for order, pic in enumerate(target.xml(path).findall('.//p:pic', NS)):
            blip = pic.find('p:blipFill/a:blip', NS)
            embed = blip.get('{' + NS['r'] + '}embed') if blip is not None else None
            if embed:
                digest = hashlib.sha256(target.zip.read(rels[embed])).hexdigest()
                pictures.append((number, order, digest, pic))
    for index, person, filename in expected:
        rows = [row for row in portraits if row.get('filename') == filename]
        if len(rows) != 1:
            continue
        digest = rows[0].get('sha256')
        original_digest = rows[0].get('original_sha256')
        original_asset = team / rows[0].get('original', '')
        check(original_asset.is_file() and
              hashlib.sha256(original_asset.read_bytes()).hexdigest() == original_digest,
              f'{person}: preserved original file differs from provenance')
        asset = team / filename
        check(asset.is_file(), f'{person}: grey variant file is missing')
        if asset.is_file():
            check(hashlib.sha256(asset.read_bytes()).hexdigest() == digest,
                  f'{person}: grey variant differs from the reviewed manifest hash')
        matches = [p for p in pictures if p[2] == digest]
        check(len(matches) == 1, f'{person}: grey variant must be embedded exactly once')
        if not matches:
            continue
        number, order, _, pic = matches[0]
        check(number == 3, f'{person}: grey variant belongs only on team slide 3')
        expected_bounds = tuple(round(v * 914400) for v in
                                (0.70 + index * 2.46, 2.18, 2.10, 2.10))
        check(all(abs(a - b) <= 2 for a, b in zip(bounds(pic), expected_bounds)),
              f'{person}: grey frame moved or changed size')
        geometry = pic.find('p:spPr/a:prstGeom', NS)
        check(geometry is not None and geometry.get('prst') == 'ellipse',
              f'{person}: grey frame must be circular')
        props = pic.find('p:nvPicPr/p:cNvPr', NS)
        check(props is not None and
              props.get('name') == 'Grey background — ' + person and
              props.get('descr') == 'Porträt von ' + person + ' — grauer Hintergrund' and
              props.get('hidden') not in ('1', 'true'),
              f'{person}: grey variant name/alt text/visibility is incorrect')
        column = [p for p in pictures if p[0] == 3 and
                  all(abs(a - b) <= 2 for a, b in zip(bounds(p[3]), expected_bounds))]
        check(len(column) >= 2 and order == max(p[1] for p in column),
              f'{person}: grey variant must be above the retained original photograph')
        originals = [p for p in column if p[1] < order and p[2] == original_digest]
        check(len(originals) == 1, f'{person}: correct original must remain beneath grey variant')
        if originals:
            previous = originals[0][3]
            old_crop = previous.find('p:blipFill/a:srcRect', NS)
            new_crop = pic.find('p:blipFill/a:srcRect', NS)
            check((old_crop.attrib if old_crop is not None else {}) ==
                  (new_crop.attrib if new_crop is not None else {}),
                  f'{person}: grey variant must preserve original photograph crop')


def check_uniform_slide_grid(target, check):
    """Independent native geometry/style contract, not imported from authoring."""
    emu = 914400
    source_by_page = {pdf_page: source for source, _, pdf_page in SOURCE_MAPPING}
    number_by_page = {pdf_page: number for _, number, pdf_page in SOURCE_MAPPING}
    number_by_page[13] = 13

    def name(shape):
        props = shape.find('p:nvSpPr/p:cNvPr', NS)
        if props is None:
            props = shape.find('p:nvPicPr/p:cNvPr', NS)
        return props.get('name', '') if props is not None else ''

    def geometry(shape):
        transform = shape.find('p:spPr/a:xfrm', NS)
        if transform is None:
            return ()
        offset, extent = transform.find('a:off', NS), transform.find('a:ext', NS)
        return tuple(int(node.get(attr, '-1')) if node is not None else -1
                     for node, attr in [(offset, 'x'), (offset, 'y'), (extent, 'cx'), (extent, 'cy')])

    def box(shape, expected):
        return len(geometry(shape)) == 4 and all(abs(actual - round(wanted * emu)) <= 2
                      for actual, wanted in zip(geometry(shape), expected))

    def style(shape, size, bold, color=None, align='l'):
        body = shape.find('p:txBody', NS)
        if body is None:
            return False
        for paragraph in body.findall('a:p', NS):
            props = paragraph.find('a:pPr', NS)
            if props is None or props.get('algn', 'l') != align:
                return False
            default = props.find('a:defRPr', NS)
            runs = paragraph.findall('a:r', NS)
            for run in runs or [None]:
                rprops = run.find('a:rPr', NS) if run is not None else None
                def attr(key, fallback=None):
                    return (rprops.get(key) if rprops is not None and rprops.get(key) is not None
                            else default.get(key, fallback) if default is not None else fallback)
                if attr('sz') != str(round(size * 100)) or attr('b', '0') not in (('1', 'true') if bold else ('0', 'false')):
                    return False
                latin = rprops.find('a:latin', NS) if rprops is not None else None
                if latin is None and default is not None:
                    latin = default.find('a:latin', NS)
                if latin is None or latin.get('typeface') != 'Liberation Sans':
                    return False
                if color:
                    fill = rprops.find('a:solidFill/a:srgbClr', NS) if rprops is not None else None
                    if fill is None and default is not None:
                        fill = default.find('a:solidFill/a:srgbClr', NS)
                    if fill is None or fill.get('val') != color:
                        return False
        return True

    for pdf_page, path in enumerate(target.slides, 1):
        root = target.xml(path)
        shapes = list(root.find('p:cSld/p:spTree', NS))
        label = f'PDF{pdf_page}: standard slide grid'
        numbers = [shape for shape in shapes if name(shape) == 'Presentation page number']
        expected = number_by_page.get(pdf_page)
        check(len(numbers) == (0 if expected is None else 1), label + ': exactly one number except the two unnumbered supplements')
        if numbers and expected is not None:
            number = numbers[0]
            check(values(number, './/a:t') == [str(expected)], label + ': numbered footer text')
            check(box(number, (12.13, 7.05, .55, .20)), label + ': numbered footer geometry')
            dark = source_by_page.get(pdf_page) in (1, 16)
            check(style(number, 10, False, 'FFFFFF' if dark else '58615C', 'r'), label + ': number font/color/right alignment')
            body = number.find('p:txBody/a:bodyPr', NS)
            check(body is not None and body.get('anchor', 't') == 't' and
                  all(body.get(key) == '0' for key in ('lIns', 'rIns', 'tIns', 'bIns')),
                  label + ': number has top anchor and zero margins')
            check(number.find('.//a:fld', NS) is None, label + ': number is literal text, not a physical-page field')
            paragraphs = number.findall('p:txBody/a:p', NS)
            check(len(paragraphs) == 1 and all(
                (paragraphs[0].find(path, NS) is not None and paragraphs[0].find(path, NS).get('val') == value)
                for path, value in [('a:pPr/a:lnSpc/a:spcPct', '100000'),
                                    ('a:pPr/a:spcBef/a:spcPts', '0'),
                                    ('a:pPr/a:spcAft/a:spcPts', '0')]),
                  label + ': page-number paragraph has no extra spacing')

        logos = [shape for shape in shapes if name(shape) == 'Presentation footer logo']
        check(len(logos) == 1, label + ': one named footer logo')
        if logos:
            actual = geometry(logos[0])
            check(len(actual) == 4 and all(abs(actual[i] - round(wanted * emu)) <= 2
                                          for i, wanted in [(0, 10.15), (1, 7.01), (2, 1.55), (3, 1.55 * 516 / 3000)]),
                  label + ': footer logo position and identical navigation-lockup aspect ratio')
        footer_rules = [shape for shape in shapes if name(shape) == 'Presentation footer rule']
        check(len(footer_rules) == 1 and box(footer_rules[0], (.65, 6.99, 12.03, .009)),
              label + ': one canonical footer rule')
        # Cover and Q&A retain intentional hero typography. All content pages,
        # including the agenda and finance supplements, share one title grid.
        if source_by_page.get(pdf_page) not in (1, 16):
            titles = [shape for shape in shapes if name(shape) == 'Presentation title']
            check(len(titles) == 1, label + ': one named content title')
            if titles:
                check(box(titles[0], (.65, .55, 12.03, .82)), label + ': content title geometry')
                check(style(titles[0], 35, True), label + ': uniform 35-point content title')
            title_rules = [shape for shape in shapes if name(shape) == 'Presentation title rule']
            check(len(title_rules) == 1 and box(title_rules[0], (.65, .28, .70, .025)),
                  label + ': one canonical title accent rule')
            subtitles = [shape for shape in shapes if name(shape) == 'Presentation subtitle']
            expects_subtitle = source_by_page.get(pdf_page) in (3, 5, 7, 8, 9, 10, 11, 12, 14, 15, 17) or pdf_page in (13, 14, 15)
            check(len(subtitles) == int(expects_subtitle), label + ': original subtitle presence preserved')
            if subtitles:
                check(box(subtitles[0], (.65, 1.43, 12.03, .30)), label + ': subtitle geometry')
                check(style(subtitles[0], 14, False, 'D6E5D6' if source_by_page.get(pdf_page) == 5 else '58615C'),
                      label + ': uniform subtitle font/color')
            footer_labels = [shape for shape in shapes
                             if shape.find('p:txBody', NS) is not None
                             and values(shape, './/a:t')
                             and not ''.join(values(shape, './/a:t')).strip().isdigit()
                             and len(geometry(shape)) == 4 and geometry(shape)[1] > 6.9 * emu]
            check(len(footer_labels) == 1, label + ': one footer label')
            if footer_labels:
                check(box(footer_labels[0], (.65, 7.05, 8.8, .20)), label + ': footer label geometry')
                check(style(footer_labels[0], 10, False, '58615C'), label + ': footer label typography')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', type=Path, default=Path.home() / '.local/state/voltoshare/source-2026-11-24/Voltoshare_Slides_Final.pptx')
    parser.add_argument('--pptx', type=Path, default=ROOT / 'website-src/downloads/VoltoShare-Praesentation.pptx')
    parser.add_argument('--manifest', type=Path, default=ROOT / 'website-src/presentation-data.json')
    parser.add_argument('--skip-browser', action='store_true', help='Development-only: audit the PPTX before browser assets have been regenerated.')
    args = parser.parse_args()
    source, target = Package(args.source), Package(args.pptx)
    failures = []
    checks = 0

    def check(ok, label):
        nonlocal checks
        checks += 1
        if not ok:
            failures.append(label)

    check(len(source.slides) >= 17, 'Source does not contain 17 slides')
    check(len(target.slides) == 19, 'PPTX must contain 16 retained source slides and three finance pages')
    actual_slide_parts = [name for name in target.zip.namelist() if name.startswith('ppt/slides/slide') and name.endswith('.xml')]
    check(len(actual_slide_parts) == 19, 'PPTX retains obsolete or missing slide parts')
    browser = None
    if not args.skip_browser:
        browser = json.loads(args.manifest.read_text())
        check(len(browser['slides']) == 17, 'Browser must contain 16 retained source slides and one live finance slide')
        check(browser.get('includedSourceSlides') == SOURCE_ORDER, 'Browser source scope/order differs')
        check(browser.get('sourceSha256') == hashlib.sha256(args.source.read_bytes()).hexdigest(), 'Browser source hash differs')
        check(browser.get('revision') == hashlib.sha256(args.pptx.read_bytes()).hexdigest()[:12], 'Browser revision does not match the downloadable PPTX')
        check([s.get('number') for s in browser['slides']] == list(range(1, 18)), 'Browser numbering must remain sequential')
        check([s.get('pdfPage') for s in browser['slides']] == list(range(1, 14)) + list(range(16, 20)), 'PDF supplements must not consume website slide numbers')
        check(browser['slides'][12].get('kind') == 'finance' and browser['slides'][12].get('sourceNumber') is None, 'Web slide13 must be the live finance page')
        check('Roadmap' in browser['slides'][14]['title'] and browser['slides'][15]['title'] == 'Q&A', 'Roadmap must immediately precede Q&A')
        check(not any('So wird geladen' in s['title'] for s in browser['slides']), 'Removed charging-case slide remains published')

    for source_number, web_number, pdf_page in SOURCE_MAPPING:
        if pdf_page > len(target.slides):
            continue
        source_path = source.slides[source_number - 1]
        original = source.read_slide(source_path)
        expected = source.read_slide(source_path, authorized=(source_number, web_number))
        redesigned = target.read_slide(target.slides[pdf_page - 1])
        label = f'Source {source_number} → web {web_number}, PDF {pdf_page}'
        if source_number == 3:
            check(original['text_runs']['Bild'] == 4 and original['paragraphs']['Bild'] == 4,
                  f'{label}: source must contain four whole Bild labels')
            check(redesigned['text_runs']['Bild'] == 0 and 'Bild' not in redesigned['text'],
                  f'{label}: removed Bild labels remain')
        for key in ['text_runs', 'paragraphs', 'tables', 'chart_cache', 'chart_text', 'notes_runs', 'notes', 'hidden']:
            check(expected[key] == redesigned[key], f'{label}: {key} differs beyond authorized edits')
        check(not (original['images'] - redesigned['images']), f'{label}: source picture blobs were removed/replaced')
        if browser is not None:
            published = browser['slides'][web_number - 1]
            check(published.get('sourceNumber') == source_number and published.get('pdfPage') == pdf_page, f'{label}: browser source/PDF mapping differs')
            # The accessible transcript comes from the editable revised slide.
            # Compare exact native extraction (authoring may change z-order).
            for key in ['text', 'charts', 'notes', 'hidden']:
                check(published.get(key) == redesigned[key], f'{label}: browser {key} differs from native slide')

    for index in range(12, min(15, len(target.slides))):
        page = target.xml(target.slides[index])
        ph = [s for s in page.findall('.//p:sp', NS)
              if (s.find('p:nvSpPr/p:nvPr/p:ph', NS) is not None and
                  s.find('p:nvSpPr/p:nvPr/p:ph', NS).get('type') == 'sldNum')]
        if index == 12:
            # Footer implementation can use a field or ordinary native text.
            all_text = target.read_slide(target.slides[index])['text']
            check('13' in all_text, 'Main finance page must display website slide number 13')
            charts = target.read_slide(target.slides[index])['charts']
            expected_cash = [-17400 + 4807.920841836733 * year for year in range(11)]
            check(any(len(series['values']) == 11 and all(abs(a-b) < 1e-6 for a,b in zip(series['values'], expected_cash))
                      for chart in charts for series in chart['series']),
                  'Main finance native chart must show all 11 exact Cham baseline cashflow values')
        else:
            check(not ph, f'Finance supplement PDF{index + 1} must not have a page-number placeholder')
        check(page.find('.//a:tbl', NS) is not None, f'Finance PDF{index + 1} must contain an editable table')
    published_text = '\n'.join(target.zip.read(name).decode('utf-8', errors='ignore')
                               for name in target.zip.namelist() if name.endswith('.xml'))
    check('FlexRide' not in published_text, 'Template FlexRide branding remains in the PPTX package')
    check('So wird geladen' not in published_text, 'Removed charging-case text remains in the PPTX package')
    check('Akquise für die Liegenschaft' not in published_text, 'Removed acquisition label remains in PPTX')
    check('Öffentliches AC-Laden' not in published_text, 'Removed public AC comparison remains in PPTX')
    check_uniform_slide_grid(target, check)
    check_supplied_portraits(target, check)
    check_grey_portraits(target, check)
    if browser is not None:
        assets = ROOT / 'website-src/assets/slides'
        for ext in ['svg', 'png']:
            check({p.name for p in assets.glob('slide-*.' + ext)} == {f'slide-{i:02d}.{ext}' for i in range(1, 18)},
                  f'Browser {ext} directory must contain exactly the 17 numbered pages')
        for published in browser['slides']:
            image = published.get('image', '')
            asset = ROOT / 'website-src' / image.split('?', 1)[0].lstrip('/')
            check(image.startswith('/assets/slides/') and asset.is_file(), f'Web {published["number"]}: browser artwork missing')
            check(asset.suffix == '.png', f'Web {published["number"]}: stable raster artwork required')
        supplements = browser.get('supplementPages', [])
        check([s.get('pdfPage') for s in supplements] == [14, 15], 'Finance supplement page mapping differs')
        check(all(s.get('number') is None for s in supplements), 'Finance supplements must be unnumbered in metadata')
        for supplement in supplements:
            native = target.read_slide(target.slides[supplement['pdfPage'] - 1])
            for key in ['text', 'charts', 'notes', 'hidden']:
                check(supplement.get(key) == native[key], f'Supplement {supplement["pdfPage"]}: native {key} differs')
            image = supplement.get('image', '')
            asset = ROOT / 'website-src' / image.split('?', 1)[0].lstrip('/')
            check(asset.is_file() and asset.suffix == '.png', f'Supplement {supplement["pdfPage"]}: print artwork missing')
        pdf = args.pptx.with_suffix('.pdf')
        info = subprocess.check_output(['pdfinfo', str(pdf)], text=True)
        pages = next((line.split(':', 1)[1].strip() for line in info.splitlines() if line.startswith('Pages:')), None)
        check(pages == '19', 'PDF must have 19 pages including the two unnumbered supplements')
        # Verify actual painted footer geometry, including newly numbered hero
        # slides and native finance13. XML correctness alone missed prior drift.
        document = ET.fromstring(subprocess.check_output(['pdftotext', '-bbox', str(pdf), '-'], text=True))
        xns = {'x': 'http://www.w3.org/1999/xhtml'}
        printed_pages = document.findall('.//x:page', xns)
        footer_geometry = []
        expected_numbers = {pdf_page: web_number for _, web_number, pdf_page in SOURCE_MAPPING}
        expected_numbers[13] = 13
        for pdf_page, web_number in sorted(expected_numbers.items()):
            printed = printed_pages[pdf_page - 1] if pdf_page <= len(printed_pages) else None
            check(printed is not None, f'PDF page {pdf_page}: cannot read actual footer')
            if printed is not None:
                footer = [word for word in printed.findall('x:word', xns)
                          if float(word.get('yMin', '0')) >= float(printed.get('height')) * .92
                          and float(word.get('xMin', '0')) >= float(printed.get('width')) * .90
                          and (word.text or '').strip().isdigit()]
                check([(word.text or '').strip() for word in footer] == [str(web_number)],
                      f'PDF page {pdf_page}: printed footer must match website slide {web_number}')
                if len(footer) == 1:
                    word = footer[0]
                    bounds = tuple(float(word.get(key)) for key in ('xMax', 'yMin', 'yMax'))
                    footer_geometry.append(bounds)
                    # Top-aligned 10pt text uses the renderer's font ascender
                    # within the .20in box; the old 1.08 line spacing shifted
                    # its glyph bbox despite identical shape coordinates.
                    # Constrain the glyph box to the canonical native box and
                    # separately require one exact painted baseline for all17.
                    check(abs(bounds[0] - 12.68 * 72) < .20 and
                          7.05 * 72 <= bounds[1] < bounds[2] <= 7.25 * 72,
                          f'PDF page {pdf_page}: painted footer follows canonical right edge and vertical box')
        check(len(footer_geometry) == 17 and all(max(row[i] for row in footer_geometry) - min(row[i] for row in footer_geometry) < .20
                                                for i in range(3)),
              'All 17 actual PDF footer numbers share one right edge, top and baseline')
        for number in [13, 14, 15]:
            text = subprocess.check_output(['pdftotext', '-f', str(number), '-l', str(number), str(pdf), '-'], text=True)
            check('Cham' in text, f'PDF finance page{number} must identify Cham')
            check('Akquise für die Liegenschaft' not in text and 'Öffentliches AC-Laden' not in text,
                  f'PDF finance page{number} retains removed controls/comparison')
        for number in [14, 15]:
            bbox = subprocess.check_output(['pdftotext', '-bbox', '-f', str(number), '-l', str(number), str(pdf), '-'], text=True)
            document = ET.fromstring(bbox)
            xns = {'x': 'http://www.w3.org/1999/xhtml'}
            page = document.find('.//x:page', xns)
            if page is not None:
                footer_numbers = [w.text for w in page.findall('x:word', xns)
                                  if float(w.get('yMin', '0')) >= float(page.get('height')) * .92
                                  and (w.text or '').strip().isdigit()]
                check(not footer_numbers, f'PDF supplement{number} contains a printed footer page number')
    if failures:
        print(f'FAIL: {len(failures)} of {checks} fidelity checks failed')
        print('\n'.join(f'  - {f}' for f in failures))
        return 1
    print(f'PASS: {checks} fidelity checks across 16 retained source slides and three finance pages; only authorized content/order/numbering edits applied' + ('; browser export pending' if args.skip_browser else '; browser transcript and revision match'))
    return 0


if __name__ == '__main__':
    sys.exit(main())
