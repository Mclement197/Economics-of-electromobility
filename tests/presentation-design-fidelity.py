#!/usr/bin/env python3
"""Independent exact-content guard for the December design-only revision.

The source is the frozen, already-approved December presentation, not the older
November template. Only styling/geometry and the authorized page-10 surrounding
copy removal may change; its supplied diagram must remain exact. Reads OOXML directly with the standard
library; no authoring helpers or content exceptions imported.
"""
import argparse
from collections import Counter
import hashlib
import io
import json
from pathlib import Path, PurePosixPath
import posixpath
import re
import subprocess
import sys
import unicodedata
import xml.etree.ElementTree as ET
import zipfile

ROOT = Path(__file__).resolve().parents[1]
BASELINE = Path.home() / '.local/state/voltoshare/design-baseline-2026-12-01/VoltoShare-Praesentation.pptx'
BASELINE_SHA256 = 'db1f180863d80951d9b5c4d58ae422cc56e46c4e4cdd6c304e3390ad314ced1b'
NS = {
    'p': 'http://schemas.openxmlformats.org/presentationml/2006/main',
    'a': 'http://schemas.openxmlformats.org/drawingml/2006/main',
    'c': 'http://schemas.openxmlformats.org/drawingml/2006/chart',
    'r': 'http://schemas.openxmlformats.org/officeDocument/2006/relationships',
}


def paragraphs(node):
    """Keep exact text, paragraph breaks, explicit line breaks and whitespace."""
    result = []
    for paragraph in node.findall('a:p', NS):
        line = []
        for element in paragraph:
            if element.tag == '{' + NS['a'] + '}br':
                line.append('\v')
            elif element.tag in ('{' + NS['a'] + '}r', '{' + NS['a'] + '}fld'):
                line.extend(text.text or '' for text in element.findall('a:t', NS))
        result.append(''.join(line))
    return '\n'.join(result)


def chart_model(chart):
    result = {'title': '', 'categories': [], 'series': []}
    title = chart.find('c:chart/c:title/c:tx/c:rich', NS)
    if title is not None:
        result['title'] = paragraphs(title)
    for index, series in enumerate(chart.findall('.//c:ser', NS)):
        tx = series.find('c:tx', NS)
        name = ''.join(element.text or '' for element in tx.findall('.//c:v', NS)) if tx is not None else ''
        if index == 0:
            category = series.find('c:cat', NS)
            result['categories'] = [value.text or '' for value in category.findall('.//c:pt/c:v', NS)] if category is not None else []
        values = series.find('c:val', NS)
        result['series'].append({'name': name, 'values': [float(value.text) for value in values.findall('.//c:pt/c:v', NS)] if values is not None else []})
    return result


def glyphs(text):
    """Ignore only whitespace/layout wraps and Unicode compatibility ligatures.

    A glyph inventory is order-independent because slide layouts may reorder
    columns. It supplements the exact semantic OOXML and transcript checks;
    it cannot replace visual inspection for clipping/occlusion/reading order.
    """
    return Counter(character for character in unicodedata.normalize('NFKC', text)
                   if not character.isspace())


def pdf_text(path):
    text = subprocess.check_output(['pdftotext', '-enc', 'UTF-8', str(path), '-'], text=True)
    pages = text.split('\f')
    if pages and not pages[-1].strip():
        pages.pop()
    return pages


def workbook_fingerprint(blob):
    """Compare embedded workbook members, excluding only generated timestamps.

    ZIP container metadata and dcterms created/modified text are non-content
    rebuild artifacts. Every other member byte and core metadata value remains
    protected, including all cells, formulas, cached data and embedded assets.
    """
    with zipfile.ZipFile(io.BytesIO(blob)) as package:
        members = []
        for info in package.infolist():
            content = package.read(info)
            if info.filename == 'docProps/core.xml':
                # Replace only the two timestamp text spans, not a reserialized
                # XML tree: unrelated whitespace/attributes/metadata stay exact.
                prefixes = {prefix for _, (prefix, uri) in
                            ET.iterparse(io.BytesIO(content), events=('start-ns',))
                            if uri == 'http://purl.org/dc/terms/'}
                for prefix in prefixes:
                    for local in ('created', 'modified'):
                        tag = re.escape(((prefix + ':') if prefix else '') .encode() + local.encode())
                        pattern = rb'(<'+tag+rb'(?:\s[^<>]*?)?>)[^<]*(</'+tag+rb'\s*>)'
                        content = re.sub(pattern, rb'\g<1>\g<2>', content)
            members.append((info.filename, hashlib.sha256(content).hexdigest()))
        return tuple(sorted(members))


class Package:
    def __init__(self, path):
        self.path = path
        self.zip = zipfile.ZipFile(path)
        self.manifest = self.xml('ppt/presentation.xml')
        relationships = self.rels('ppt/presentation.xml')
        self.slides = [relationships[node.get('{' + NS['r'] + '}id')]['target']
                       for node in self.manifest.findall('p:sldIdLst/p:sldId', NS)]

    def xml(self, part):
        return ET.fromstring(self.zip.read(part))

    def rels(self, part):
        location = PurePosixPath(part)
        relfile = str(location.parent / '_rels' / (location.name + '.rels'))
        if relfile not in self.zip.namelist():
            return {}
        records = {}
        for node in self.xml(relfile):
            target = node.get('Target')
            external = node.get('TargetMode') == 'External'
            if not external:
                target = (target.lstrip('/') if target.startswith('/') else
                          posixpath.normpath(str(location.parent / target)))
            records[node.get('Id')] = {'target': target, 'type': node.get('Type'), 'external': external}
        return records

    def slide(self, path):
        node = self.xml(path)
        rels = self.rels(path)
        notes_parts = [rel['target'] for rel in rels.values()
                       if rel['type'].endswith('/notesSlide') and not rel['external']]
        notes = []
        note_body = ''
        for part in notes_parts:
            notes_xml = self.xml(part)
            notes.append(tuple(paragraphs(frame) for frame in notes_xml.findall('.//p:txBody', NS)))
            for shape in notes_xml.findall('.//p:sp', NS):
                placeholder = shape.find('p:nvSpPr/p:nvPr/p:ph', NS)
                body = shape.find('p:txBody', NS)
                if placeholder is not None and placeholder.get('type') == 'body' and body is not None:
                    note_body = paragraphs(body)
        charts = []
        chart_models = []
        for chart_ref in node.findall('.//c:chart', NS):
            part = rels[chart_ref.get('{' + NS['r'] + '}id')]['target']
            chart = self.xml(part)
            chart_models.append(chart_model(chart))
            # Every chart value and reference in document order: includes cached
            # categories, all series, constant/reference lines and axis bounds.
            semantic = tuple((element.tag, element.text or '',
                              tuple(sorted(element.attrib.items())))
                             for element in chart.iter()
                             if element.tag in ('{' + NS['c'] + '}v',
                                                '{' + NS['c'] + '}f',
                                                '{' + NS['a'] + '}t'))
            series_count = len(chart.findall('.//c:ser', NS))
            workbooks = tuple(sorted(workbook_fingerprint(self.zip.read(rel['target']))
                                     for rel in self.rels(part).values()
                                     if rel['type'].endswith('/package') and not rel['external']))
            charts.append((series_count, semantic, workbooks))
        images = Counter()
        for image in node.findall('.//a:blip', NS):
            rid = image.get('{' + NS['r'] + '}embed')
            if rid:
                images[hashlib.sha256(self.zip.read(rels[rid]['target'])).hexdigest()] += 1
        tables = []
        for table in node.findall('.//a:tbl', NS):
            tables.append(tuple(tuple(paragraphs(cell.find('a:txBody', NS))
                                      for cell in row.findall('a:tc', NS))
                                for row in table.findall('a:tr', NS)))
        # Transcript source order can change with authorized shape stacking;
        # compare exact complete strings as a multiset, not a synthesized outline.
        transcript = [paragraphs(frame) for frame in node.findall('.//p:txBody', NS)
                      if paragraphs(frame).strip()]
        for table in tables:
            transcript.extend(' · '.join(row) for row in table)
        titles = []
        for shape in node.findall('.//p:sp', NS):
            placeholder = shape.find('p:nvSpPr/p:nvPr/p:ph', NS)
            body = shape.find('p:txBody', NS)
            if placeholder is not None and placeholder.get('type') in ('title', 'ctrTitle') and body is not None:
                titles.append(paragraphs(body))
        title = next((text for text in titles if text.strip()),
                     next((text for text in transcript if text.strip() and text != 'VoltoShare'
                           and not text.strip().isdigit()), 'VoltoShare'))
        return {
            'literal_runs': Counter(text.text or '' for text in node.findall('.//a:t', NS)),
            'text_frames': Counter(paragraphs(frame) for frame in node.findall('.//p:txBody', NS)
                                   if paragraphs(frame) != ''),
            'tables': Counter(tables),
            'notes': tuple(notes),
            'charts': Counter(charts),
            'hidden_attribute': node.get('show'),
            'pictures': images,
            'transcript': Counter(transcript),
            'chart_models': chart_models,
            'note_body': note_body,
            'title': title,
        }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', type=Path, default=BASELINE)
    parser.add_argument('--output', type=Path, default=ROOT / 'website-src/downloads/VoltoShare-Praesentation.pptx')
    parser.add_argument('--manifest', type=Path, default=ROOT / 'website-src/presentation-data.json')
    parser.add_argument('--pdf', type=Path, help='Defaults to the output PowerPoint path with .pdf extension')
    parser.add_argument('--baseline-pdf', type=Path, default=BASELINE.with_suffix('.pdf'))
    parser.add_argument('--pptx-only', action='store_true', help='Development-only: audit editable deck before regenerating PDF/browser exports')
    args = parser.parse_args()
    source, output = Package(args.source), Package(args.output)
    failures = []
    checks = 0

    def check(condition, message):
        nonlocal checks
        checks += 1
        if not condition:
            failures.append(message)

    source_hash = hashlib.sha256(args.source.read_bytes()).hexdigest()
    check(source_hash == BASELINE_SHA256, 'Baseline must be the frozen approved December deck: ' + source_hash)
    check(len(source.slides) == 19, 'Baseline must contain 19 pages')
    check(len(output.slides) == len(source.slides), 'Slide count/order cannot change')
    check(len([name for name in output.zip.namelist() if re.fullmatch(r'ppt/slides/slide\d+\.xml', name)]) == 19,
          'Output package must contain exactly 19 active slide XML parts')
    check(source.manifest.find('p:sldSz', NS).attrib == output.manifest.find('p:sldSz', NS).attrib,
          'Slide aspect ratio/dimensions cannot change')
    # Selection is content too: the approved business-model matrix uses white
    # option lettering on a green highlight. Read the choice state independently
    # from OOXML, not from the authoring script's list of selected shape IDs.
    option_ids = {'22', '23', '25', '26', '27', '28', '29', '30',
                  '45', '47', '49', '51', '54', '56', '58', '60', '63', '65'}
    def matrix_choices(package):
        choices = {}
        for shape in package.xml(package.slides[3]).findall('.//p:sp', NS):
            identity = shape.find('p:nvSpPr/p:cNvPr', NS)
            if identity is None or identity.get('id') not in option_ids:
                continue
            body = shape.find('p:txBody', NS)
            colors = [color.get('val', '').upper()
                      for color in body.findall('.//a:rPr/a:solidFill/a:srgbClr', NS)]
            choices[paragraphs(body)] = bool(colors) and all(color == 'FFFFFF' for color in colors)
        return choices
    original_choices, revised_choices = matrix_choices(source), matrix_choices(output)
    for label, selected in original_choices.items():
        check(revised_choices.get(label) == selected,
              f'Page 4: business-model option selection changed: {label!r}')
    manifest = None
    rendered, baseline_rendered = [], []
    if not args.pptx_only:
        manifest = json.loads(args.manifest.read_text())
        slides = manifest.get('slides', [])
        supplements = manifest.get('supplementPages', [])
        pages = sorted(slides + supplements, key=lambda page: page.get('pdfPage', 0))
        revision = hashlib.sha256(args.output.read_bytes()).hexdigest()[:12]
        check(manifest.get('revision') == revision, 'Browser revision must match the audited editable deck')
        check(len(slides) == 17 and len(supplements) == 2 and manifest.get('pdfPageCount') == 19,
              'Browser inventory must contain 17 slides and two export supplements')
        check([page.get('pdfPage') for page in pages] == list(range(1, 20)), 'Browser must map every native page exactly once')
        check([page.get('number') for page in slides] == list(range(1, 18)), 'Website sequence/numbering must remain unchanged')
        check([page.get('pdfPage') for page in slides] == list(range(1, 14)) + [16, 17, 18, 19],
              'Website must retain the existing PDF page mapping')
        check([page.get('pdfPage') for page in supplements] == [14, 15] and all(page.get('number') is None for page in supplements),
              'Finance supplements must remain unnumbered at native pages 14/15')
        check(len(slides) > 12 and slides[12].get('kind') == 'finance', 'Interactive finance step must remain at website slide 13')
        rendered = pdf_text(args.pdf or args.output.with_suffix('.pdf'))
        baseline_rendered = pdf_text(args.baseline_pdf)
        check(len(rendered) == len(source.slides) == len(baseline_rendered), 'Native PDF and frozen baseline must contain 19 pages')
    for number, (source_part, output_part) in enumerate(zip(source.slides, output.slides), 1):
        before, after = source.slide(source_part), output.slide(output_part)
        if number == 10:
            # Latest correction: exact supplied diagram, including its icons and
            # styling, framed by the standard header/footer. Keep this contract
            # independent of the authoring implementation.
            expected_frames = [
                'Produkt: Leistungsversprechen und Ertragsmodell',
                'Wer bekommt was, und wer bezahlt wen', 'VoltoShare', '10',
            ]
            before['text_frames'] = before['transcript'] = Counter(expected_frames)
            before['literal_runs'] = Counter(expected_frames)
            diagram_hash = hashlib.sha256((ROOT / 'design/presentation-assets/december-2026/revenue-model.jpg').read_bytes()).hexdigest()
            check(before['pictures'][diagram_hash] == 1, 'Page 10: baseline contains the supplied revenue diagram')
            check(after['pictures'][diagram_hash] == 1, 'Page 10: exact original revenue diagram bytes required')
            check(set(after['pictures']).issubset(before['pictures']), 'Page 10: only original diagram and baseline logos may appear')

            node = output.xml(output_part)
            relationships = output.rels(output_part)
            diagrams = []
            for picture in node.findall('.//p:pic', NS):
                blip = picture.find('p:blipFill/a:blip', NS)
                rid = blip.get('{' + NS['r'] + '}embed') if blip is not None else None
                if rid and hashlib.sha256(output.zip.read(relationships[rid]['target'])).hexdigest() == diagram_hash:
                    diagrams.append(picture)
            check(len(diagrams) == 1, 'Page 10: exactly one original diagram picture')
            if len(diagrams) == 1:
                picture = diagrams[0]
                transform = picture.find('p:spPr/a:xfrm', NS)
                offset = transform.find('a:off', NS) if transform is not None else None
                extent = transform.find('a:ext', NS) if transform is not None else None
                expected_x, expected_y, expected_w = [round(value * 914400) for value in (.65, 2.05, 12.03)]
                # Supplied JPEG is 1196 x 434 pixels, independently inspected.
                expected_h = round(expected_w * 434 / 1196)
                check(offset is not None and extent is not None and
                      abs(int(offset.get('x')) - expected_x) <= 1 and
                      abs(int(offset.get('y')) - expected_y) <= 1 and
                      abs(int(extent.get('cx')) - expected_w) <= 1 and
                      abs(int(extent.get('cy')) - expected_h) <= 1,
                      'Page 10: diagram must be enlarged to 12.03in without stretching at x=.65/y=2.05')
                check(transform is not None and all(transform.get(key, '0') == '0'
                      for key in ('rot', 'flipH', 'flipV')), 'Page 10: diagram must not rotate or flip')
                crop = picture.find('p:blipFill/a:srcRect', NS)
                check(crop is None or all(int(value) == 0 for value in crop.attrib.values()),
                      'Page 10: original diagram must not be cropped')
                blip = picture.find('p:blipFill/a:blip', NS)
                check(all(child.tag == '{' + NS['a'] + '}extLst' for child in blip),
                      'Page 10: no recolouring, opacity or other image effects')

            def furniture_geometry(node, name):
                for shape in node.findall('.//p:sp', NS) + node.findall('.//p:pic', NS):
                    identity = shape.find('p:nvSpPr/p:cNvPr', NS)
                    if identity is None:
                        identity = shape.find('p:nvPicPr/p:cNvPr', NS)
                    if identity is not None and identity.get('name') == name:
                        transform = shape.find('p:spPr/a:xfrm', NS)
                        if transform is not None:
                            return tuple((child.tag, tuple(sorted(child.attrib.items()))) for child in transform)
                return None

            node = output.xml(output_part)
            adjacent = output.xml(output.slides[8])
            for name in ('Presentation title', 'Presentation subtitle',
                         'Presentation page number', 'Presentation footer logo',
                         'Presentation footer rule'):
                actual = furniture_geometry(node, name)
                check(actual is not None and actual == furniture_geometry(adjacent, name),
                      'Page 10: standard header/footer geometry differs from page 9: ' + name)
        for key in ('literal_runs', 'text_frames', 'tables', 'notes', 'charts', 'hidden_attribute'):
            same = before[key] == after[key]
            detail = ''
            if not same and isinstance(before[key], Counter):
                detail = '\n      missing: ' + repr(before[key] - after[key])[:1800]
                detail += '\n      added: ' + repr(after[key] - before[key])[:1800]
            check(same, f'Page {number}: {key} changed' + detail)
        missing_pictures = before['pictures'] - after['pictures']
        check(not missing_pictures, f'Page {number}: original image occurrence(s) lost: {dict(missing_pictures)}')
        if manifest is not None:
            matching = [page for page in pages if page.get('pdfPage') == number]
            check(len(matching) == 1, f'Page {number}: exactly one browser manifest entry')
            if matching:
                page = matching[0]
                check(Counter(page.get('text', [])) == before['transcript'], f'Page {number}: accessible transcript changed')
                check(page.get('charts') == before['chart_models'], f'Page {number}: accessible chart values/categories/series changed')
                check(page.get('notes') == before['note_body'], f'Page {number}: accessible speaker notes changed')
                check(page.get('hidden') == (before['hidden_attribute'] == '0'), f'Page {number}: browser hidden flag changed')
                # Cover and live-finance titles intentionally use established
                # manifest labels; do not derive them from a reordered shape list.
                expected_title = ('VoltoShare' if number == 1 else 'Finanzen: Cham'
                                  if number == 13 else before['title'])
                check(page.get('title') == expected_title, f'Page {number}: established accessible title changed')
                image = page.get('image', '')
                artwork = args.manifest.parent / image.split('?', 1)[0].lstrip('/')
                check(artwork.is_file() and image.endswith('?v=' + revision), f'Page {number}: current revision artwork missing')
            if number <= len(rendered) and number <= len(baseline_rendered):
                expected = Counter()
                for text, occurrences in before['literal_runs'].items():
                    expected.update({character: count * occurrences for character, count in glyphs(text).items()})
                # Baseline page 19 already lacks one literal hyphen in Poppler's
                # extracted text. Do not make redesign fix source-render quirks.
                # Calculate, rather than broaden, that baseline-only allowance.
                if number != 10:
                    expected -= expected - glyphs(baseline_rendered[number - 1])
                missing = expected - glyphs(rendered[number - 1])
                check(not missing, f'Page {number}: PDF loses selectable source glyphs: {dict(missing)}')
    if failures:
        print(f'FAIL: {len(failures)} of {checks} design-only fidelity checks failed')
        print('\n'.join('  - ' + failure for failure in failures))
        return 1
    print(f'PASS: {checks} exact design-only fidelity checks; {len(output.slides)} pages in unchanged order; '
          'content preserved except authorized page-10 surrounding-copy removal; original diagram exact.')
    if manifest is not None:
        print('Browser transcript/data/notes and 19-page PDF selectable-text coverage also verified; visual review remains required.')
    print('Frozen baseline SHA-256: ' + source_hash)
    return 0


if __name__ == '__main__':
    sys.exit(main())
