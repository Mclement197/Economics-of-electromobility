#!/usr/bin/env python3
"""Check the authorized first 17 slides against the untouched full source PPTX.

Standard library only. Shape order/position, font styling and decorative logos
may change. Source text, pictures, chart data, notes and hidden flags may not,
except the four standalone "Bild" labels on slide 3 explicitly removed by
Mathis on 28 November 2026.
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
import xml.etree.ElementTree as ET
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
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

    def read_slide(self, path):
        root = self.xml(path)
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
    included = source.slides[:17]
    check(len(target.slides) == 17, 'PPTX must end after source slide 17')
    actual_slide_parts = [name for name in target.zip.namelist() if name.startswith('ppt/slides/slide') and name.endswith('.xml')]
    check(len(actual_slide_parts) == 17, 'PPTX retains unwanted appendix slide parts')
    browser = None
    if not args.skip_browser:
        browser = json.loads(args.manifest.read_text())
        check(len(browser['slides']) == 17, 'Browser must end after source slide 17')
        check(browser.get('includedSourceSlides') == list(range(1,18)), 'Browser source scope differs')
        check(browser.get('sourceSha256') == hashlib.sha256(args.source.read_bytes()).hexdigest(), 'Browser source hash differs')
        check(browser.get('revision') == hashlib.sha256(args.pptx.read_bytes()).hexdigest()[:12], 'Browser revision does not match the downloadable PPTX')

    for index, source_path in enumerate(included):
        if index >= len(target.slides):
            break
        original, redesigned = source.read_slide(source_path), target.read_slide(target.slides[index])
        label = f'Slide {index + 1}'
        expected = original.copy()
        if index == 2:
            # The only authorized source-text omission: four whole photo labels.
            # Never filter substrings or normalize any other source wording.
            check(original['text_runs']['Bild'] == 4
                  and original['paragraphs']['Bild'] == 4
                  and original['text'].count('Bild') == 4,
                  f'{label}: source must contain exactly four standalone Bild labels')
            for key in ['text_runs', 'paragraphs']:
                expected[key] = original[key] - Counter({'Bild': 4})
            expected['text'] = [text for text in original['text'] if text != 'Bild']
            check(redesigned['text_runs']['Bild'] == 0
                  and redesigned['paragraphs']['Bild'] == 0
                  and 'Bild' not in redesigned['text'],
                  f'{label}: removed Bild labels remain in the editable slide')
        for key in ['text_runs', 'paragraphs', 'tables', 'chart_cache', 'chart_text', 'notes_runs', 'notes', 'hidden']:
            check(expected[key] == redesigned[key], f'{label}: {key} differs')
        check(not (original['images'] - redesigned['images']), f'{label}: source picture blobs were removed/replaced')
        if browser is not None and index < len(browser['slides']):
            published = browser['slides'][index]
            check(published.get('number') == index + 1, f'{label}: browser order differs')
            for key in ['text', 'charts', 'notes', 'hidden']:
                check(published.get(key) == expected[key], f'{label}: browser {key} differs')
            image = published.get('image', '')
            asset = ROOT / 'website-src' / image.split('?', 1)[0].lstrip('/')
            check(image.startswith('/assets/slides/') and asset.is_file(), f'{label}: browser artwork missing')
            check(asset.suffix == '.png', f'{label}: browser must use stable raster artwork')
    check_supplied_portraits(target, check)
    check_grey_portraits(target, check)
    if browser is not None:
        assets = ROOT / 'website-src/assets/slides'
        check({p.name for p in assets.glob('slide-*.svg')} == {f'slide-{i:02d}.svg' for i in range(1,18)}, 'Browser artwork directory retains obsolete appendix pages')
        check({p.name for p in assets.glob('slide-*.png')} == {f'slide-{i:02d}.png' for i in range(1,18)}, 'Browser raster directory must contain exactly 17 pages')
    if failures:
        print(f'FAIL: {len(failures)} of {checks} fidelity checks failed')
        print('\n'.join(f'  - {f}' for f in failures))
        return 1
    print(f'PASS: {checks} fidelity checks across the first {len(included)} source slides; source text preserved except the four authorized Bild labels; notes, chart values, images and hidden flags preserved' + ('; browser export pending' if args.skip_browser else '; browser transcript and revision match'))
    return 0


if __name__ == '__main__':
    sys.exit(main())
