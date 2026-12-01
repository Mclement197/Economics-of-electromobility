#!/usr/bin/env python3
"""Independent acceptance checks for the 1 December supplied PDF update.

Uses Poppler and Python's standard library. Scope and mappings are intentionally
specified here, not imported from the authoring implementation. The historical
checker supplies only Office package parsers and unchanged portrait assertions.
PDF token coverage ignores layout/punctuation, footer numbering, the removed
Bild placeholders, Mathis's replaced student-number placeholder, and numerical
axis ticks (the original financial chart caches are compared exactly instead).
"""
import argparse
from collections import Counter
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import subprocess
import sys
import unicodedata
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
SOURCE_SHA256 = 'ff1ccde84dde4e8cab98332db0d6fbe3edd674bac8a8abc86e6cb460fc5b924d'
TEMPLATE_ORDER = [1, 2, 3, 4, 5, 6, 7, 9, 10, 11, 12, 14, 15, 8, 16, 17]
# Input PDF page, immutable template slide, website step, output PDF page.
SOURCE_PDF_MAPPING = {source: page for page, source in enumerate([1,2,3,4,5,6,7,9,10,11,12,14,15,16,17], 1)}
MAPPING = [(SOURCE_PDF_MAPPING.get(source), source, i + 1 if i < 12 else i + 2,
            i + 1 if i < 12 else i + 4) for i, source in enumerate(TEMPLATE_ORDER)]
XNS = {'x': 'http://www.w3.org/1999/xhtml'}
spec = importlib.util.spec_from_file_location('historical_fidelity', ROOT / 'tests/presentation-fidelity.py')
helpers = importlib.util.module_from_spec(spec)
spec.loader.exec_module(helpers)
NS = helpers.NS


def pdf_pages(path):
    document = ET.fromstring(subprocess.check_output(['pdftotext', '-bbox', str(path), '-'], text=True))
    return document.findall('.//x:page', XNS)


def tokens(text):
    """Typography-neutral word/number tokens, with Swiss group separators joined."""
    text = unicodedata.normalize('NFKC', text).casefold()
    text = text.replace('\ufffe', '-').replace('\u00ad', '')
    text = re.sub(r'(?<=\d)[’\u0027](?=\d)', '', text)
    return Counter(re.findall(r'[^\W_]+', text, flags=re.UNICODE))


def source_content(page, number, native=False):
    width, height = float(page.get('width')), float(page.get('height'))
    words = []
    for word in page.findall('x:word', XNS):
        text = word.text or ''
        x, y = float(word.get('xMin')), float(word.get('yMin'))
        if y >= height * .94:  # Template footer/printed source numbering.
            continue
        if number == 3 and text in ('Bild', 'XX-XXX-XXX'):
            continue
        # Native charts derive their ticks from axis scale; ticks aren't editable
        # text shapes. Cache values/data are audited separately against source.
        if number in (12, 13) and x >= width * .52 and height * .26 < y < height * .81:
            if not any(c.isalpha() for c in text) or (native and text == 'J.'):
                continue
        words.append(text)
    return tokens(' '.join(words))


def native_semantic_text(slide):
    pieces = list(slide['text'])
    for chart in slide['charts']:
        pieces.append(chart['title'])
        pieces.extend(chart['categories'])
        for series in chart['series']:
            pieces.append(series['name'])
            pieces.extend(f'{v:g}' for v in series['values'])
    return '\n'.join(pieces)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', type=Path, default=Path.home() / '.local/state/voltoshare/source-2026-12-01/Voltoshare_Slides_Final.pdf')
    parser.add_argument('--template', type=Path, default=Path.home() / '.local/state/voltoshare/source-2026-11-24/Voltoshare_Slides_Final.pptx')
    parser.add_argument('--root', type=Path, default=ROOT / 'website-src', help='Website source, staged, or deployed root')
    args = parser.parse_args()
    pptx = args.root / 'downloads/VoltoShare-Praesentation.pptx'
    target = helpers.Package(pptx)
    template = helpers.Package(args.template)
    manifest = json.loads((args.root / 'presentation-data.json').read_text())
    source = pdf_pages(args.source)
    rendered = pdf_pages(pptx.with_suffix('.pdf'))
    failures, checks = [], 0

    def check(ok, label):
        nonlocal checks
        checks += 1
        if not ok:
            failures.append(label)

    check(hashlib.sha256(args.source.read_bytes()).hexdigest() == SOURCE_SHA256, 'Source must be the supplied 1 December PDF')
    check(manifest.get('sourceSha256') == SOURCE_SHA256 and manifest.get('sourceType') == 'pdf', 'Manifest PDF provenance differs')
    check(manifest.get('revision') == hashlib.sha256(pptx.read_bytes()).hexdigest()[:12], 'Artwork revision must match editable PowerPoint')
    check(len(source) == 48, 'Supplied source must contain 48 PDF pages')
    check(len(target.slides) == 19 and len(rendered) == 19, 'PowerPoint/PDF must each contain 19 active pages')
    parts = [p for p in target.zip.namelist() if re.fullmatch(r'ppt/slides/slide\d+\.xml', p)]
    check(len(parts) == 19, 'PowerPoint package retains obsolete/missing slide parts')
    slides, supplements = manifest.get('slides', []), manifest.get('supplementPages', [])
    check(len(slides) == 17 and manifest.get('pdfPageCount') == 19, 'Manifest must describe 17 website steps / 19 export pages')
    check(manifest.get('includedSourcePdfPages') == list(range(1, 16)), 'Only source PDF pages 1–15 are included')
    check(manifest.get('includedSourceSlides') == TEMPLATE_ORDER and manifest.get('templateSourceSlides') == TEMPLATE_ORDER, 'Template slide mapping differs')
    check([p.get('number') for p in slides] == list(range(1, 18)), 'Website numbering must be consecutive')
    check([p.get('pdfPage') for p in slides] == list(range(1, 14)) + [16, 17, 18, 19], 'Output PDF mapping must skip only supplements')
    check([p.get('pdfPage') for p in supplements] == [14, 15], 'Finance supplements must follow the numbered Cham step')
    check(len(slides) > 12 and slides[12].get('kind') == 'finance' and slides[12].get('sourcePdfPage') is None, 'Existing Cham finance step must remain clearly separate')
    check(len(slides) > 15 and slides[14].get('title') == 'Roadmap' and slides[15].get('title') == 'Q&A', 'Current visible Roadmap remains immediately before Q&A')

    for source_page, template_number, web_number, pdf_page in MAPPING:
        label = f'Source PDF {source_page} → web {web_number}, export {pdf_page}'
        if pdf_page > len(target.slides) or web_number > len(slides) or (source_page is not None and source_page > len(source)):
            continue
        actual = target.read_slide(target.slides[pdf_page - 1])
        published = slides[web_number - 1]
        check(published.get('sourceNumber') == template_number and published.get('sourcePdfPage') == source_page and published.get('pdfPage') == pdf_page, label + ': provenance/order')
        check(not actual['hidden'] and published.get('hidden') is False, label + ': no hidden slide')
        for key in ('text', 'charts', 'notes', 'hidden'):
            check(published.get(key) == actual[key], label + f': browser {key} must match independently parsed Office XML')
        original = template.read_slide(template.slides[template_number - 1], authorized=(template_number, web_number))
        expected = source_content(source[source_page - 1], source_page) if source_page is not None else tokens(native_semantic_text(original))
        if source_page is None:
            for key in ('paragraphs', 'chart_cache', 'chart_text', 'charts', 'notes', 'hidden'):
                check(actual[key] == original[key], label + f': existing Roadmap {key} must remain unchanged')
        # The copied-source bitmap on Papieri may contain redundant words, but
        # only selectable source text is mandatory in editable/reading output.
        native_text = native_semantic_text(actual)
        browser_text = native_semantic_text(published)
        pdf_text = ' '.join(w.text or '' for w in rendered[pdf_page - 1].findall('x:word', XNS))
        for medium, text in [('native', native_text), ('browser', browser_text), ('PDF', pdf_text)]:
            wanted = source_content(source[source_page - 1], source_page, native=medium != 'PDF') if source_page is not None else expected
            missing = wanted - tokens(text)
            check(not missing, label + f': {medium} missing source tokens {dict(missing)}')
        original = template.read_slide(template.slides[template_number - 1])
        if template_number in (14, 15):
            def chart_formats(package, path):
                rels = package.rels(path)
                charts = [package.xml(rels[c.get('{' + NS['r'] + '}id')]) for c in package.xml(path).findall('.//c:chart', NS)]
                return [[node.attrib for node in chart.findall('.//c:numFmt', NS)] for chart in charts]
            check(chart_formats(target, target.slides[pdf_page - 1]) == chart_formats(template, template.slides[template_number - 1]), label + ': original chart number/label formatting retained')
            for key in ('chart_cache', 'chart_text', 'charts'):
                check(actual[key] == original[key], label + f': original financial {key} must stay editable and unchanged')

    for page in slides + supplements:
        index = page.get('pdfPage', 0) - 1
        if not 0 <= index < len(target.slides):
            continue
        actual = target.read_slide(target.slides[index])
        check(not actual['hidden'] and page.get('hidden') is False, f'Export {index + 1}: hidden-slide exclusion')
        check(page.get('text') == actual['text'] and page.get('charts') == actual['charts'], f'Export {index + 1}: native/transcript agreement')
        image = page.get('image', '')
        asset = args.root / image.split('?', 1)[0].lstrip('/')
        check(asset.is_file() and asset.suffix == '.png' and image.endswith('?v=' + manifest['revision']), f'Export {index + 1}: artwork exists with current revision')
        if page.get('sourceNumber') is None:
            native = target.xml(target.slides[index])
            check(native.find('.//a:tbl', NS) is not None, f'Cham export {index + 1}: editable table required')
            check('Cham' in '\n'.join(actual['text']), f'Cham export {index + 1}: explicit scenario label')
            if page.get('number') is None:
                check(page.get('sourcePdfPage') is None, 'Supplement cannot claim supplied-PDF origin')
                footer = [w.text for w in rendered[index].findall('x:word', XNS) if float(w.get('yMin')) > float(rendered[index].get('height')) * .92 and (w.text or '').isdigit()]
                check(not footer, f'Supplement export {index + 1}: no printed page number')
            else:
                values = [-17400 + 4807.920841836733 * year for year in range(11)]
                check(any(len(series['values']) == 11 and all(abs(a - b) < 1e-6 for a, b in zip(series['values'], values)) for c in actual['charts'] for series in c['series']), 'Cham cashflow chart must retain all exact shared-model baseline values')
        if page.get('number') is not None:
            printed = rendered[index]
            footer = [w.text for w in printed.findall('x:word', XNS) if float(w.get('yMin')) > float(printed.get('height')) * .92 and float(w.get('xMin')) > float(printed.get('width')) * .90 and (w.text or '').isdigit()]
            check(footer == [str(page['number'])], f'Export {index + 1}: printed footer matches website number')

    team = target.read_slide(target.slides[2])
    team_text = '\n'.join(team['text'])
    check('24-625-303' in team_text and 'XX-XXX-XXX' not in team_text and 'Bild' not in team['text'], 'Team retains corrected Mathis student number and excludes placeholders')
    helpers.check_supplied_portraits(target, check)
    helpers.check_grey_portraits(target, check)
    for ext in ('png', 'svg'):
        expected = {f'slide-{i:02d}.{ext}' for i in range(1, 18)} | {f'finance-assumptions.{ext}', f'finance-details.{ext}'}
        check({p.name for p in (args.root / 'assets/slides').glob('*.' + ext)} == expected, f'Only active {ext} artwork is published')
    package_text = '\n'.join(target.zip.read(n).decode('utf-8', errors='replace') for n in target.zip.namelist() if n.endswith('.xml'))
    for excluded in ('FlexRide', 'Agglomerationstheorie', 'Besucherströme', 'Case: So wird geladen'):
        check(excluded not in package_text and excluded not in json.dumps(manifest, ensure_ascii=False), f'Excluded material remains: {excluded}')
    if failures:
        print(f'FAIL: {len(failures)} of {checks} December fidelity checks failed')
        print('\n'.join('  - ' + failure for failure in failures))
        return 1
    print(f'PASS: {checks} December fidelity checks; all 15 supplied VoltoShare pages covered, 17 website steps / 19 editable native/PDF pages, hidden and tourism slides excluded.')
    return 0


if __name__ == '__main__':
    sys.exit(main())
