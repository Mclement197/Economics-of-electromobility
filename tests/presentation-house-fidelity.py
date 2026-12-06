"""Independent preservation gate for the slide-11 house and slide-1 website QR.

Run after native export. No design-module constants are imported: this gate
defines the authorized edit boundary and expected factual labels separately.
"""
import argparse
from collections import Counter
from copy import deepcopy
import hashlib
import json
from pathlib import Path
import posixpath
import subprocess
import xml.etree.ElementTree as ET
from zipfile import ZipFile

from pptx import Presentation
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches

ROOT = Path(__file__).resolve().parents[1]
BASE_SHA = '1fbdfb11b70a75499338cd84d9b6fb03eadc22cb9e262f806ceaba4855df20fa'
PREFIX = 'Papieri house · '
WEBSITE = 'https://website-electromobility.mclement.ch/'
NS = {
    'p': 'http://schemas.openxmlformats.org/presentationml/2006/main',
    'r': 'http://schemas.openxmlformats.org/officeDocument/2006/relationships',
}
checks = 0


def eq(actual, expected, label):
    global checks
    assert actual == expected, (label, actual, expected)
    checks += 1


def digest(data):
    return hashlib.sha256(data).hexdigest()


def bounds(shape):
    return shape.left, shape.top, shape.width, shape.height


def walk(shapes):
    for shape in shapes:
        if shape.shape_type == 6:
            yield from walk(shape.shapes)
        else:
            yield shape


def ordered_parts(package):
    """Resolve actual presentation order, not a lexical slide-file ordering."""
    rels = ET.fromstring(package.read('ppt/_rels/presentation.xml.rels'))
    targets = {rel.get('Id'): posixpath.normpath(posixpath.join('ppt', rel.get('Target'))).lstrip('/')
               for rel in rels}
    tree = ET.fromstring(package.read('ppt/presentation.xml'))
    return [targets[node.get('{' + NS['r'] + '}id')]
            for node in tree.findall('p:sldIdLst/p:sldId', NS)]


def relationship_payloads(package, owner):
    relfile = posixpath.join(posixpath.dirname(owner), '_rels', posixpath.basename(owner) + '.rels')
    if relfile not in package.namelist():
        return Counter()
    result = Counter()
    for rel in ET.fromstring(package.read(relfile)):
        target = rel.get('Target')
        if rel.get('TargetMode') == 'External':
            result[(rel.get('Type'), 'external', target)] += 1
        else:
            resolved = posixpath.normpath(posixpath.join(posixpath.dirname(owner), target)).lstrip('/')
            result[(rel.get('Type'), 'internal', digest(package.read(resolved)))] += 1
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--baseline', type=Path,
                        default=Path.home() / '.local/state/voltoshare/house-baseline-2026-12-06')
    parser.add_argument('--root', type=Path, default=ROOT / 'website-src')
    args = parser.parse_args()
    before_path = args.baseline / 'VoltoShare-Praesentation.pptx'
    after_path = args.root / 'downloads/VoltoShare-Praesentation.pptx'
    eq(digest(before_path.read_bytes()), BASE_SHA, 'verified frozen final baseline')
    before, after = Presentation(before_path), Presentation(after_path)
    eq(len(before.slides), 18, 'baseline page count')
    eq(len(after.slides), 18, 'final page count')
    qr_asset = (ROOT / 'design/presentation-assets/qr/website.png').read_bytes()
    old_qa_qr = [shape for shape in before.slides[16].shapes if shape.name == 'Q&A website QR code']
    eq(len(old_qa_qr), 1, 'baseline has the already-verified Q&A website QR')
    eq(qr_asset, old_qa_qr[0].image.blob, 'QR asset is exactly the previously verified website QR')
    eq(old_qa_qr[0].element.xpath('./p:nvPicPr/p:cNvPr')[0].get('descr'), 'QR code: ' + WEBSITE,
       'baseline QR website URL')

    original_cover = {shape.shape_id: shape for shape in before.slides[0].shapes}
    final_cover = {shape.shape_id: shape for shape in after.slides[0].shapes}
    eq(set(original_cover).issubset(final_cover), True, 'all original cover shapes retained')
    for sid, shape in original_cover.items():
        eq(final_cover[sid].element.xml, shape.element.xml, f'cover shape {sid}: exact original XML')
    added_cover = [shape for sid, shape in final_cover.items() if sid not in original_cover]
    eq(len(added_cover), 1, 'cover adds exactly one shape')
    cover_qr = added_cover[0]
    eq(cover_qr.name, 'Cover website QR code', 'authorized cover picture name')
    eq(cover_qr.shape_type, 13, 'cover addition is a native picture')
    eq(cover_qr.image.blob, qr_asset, 'cover uses exact original website QR image bytes')
    eq(bounds(cover_qr), tuple(map(Inches, (.9, 4.2, 2.1, 2.1))), 'cover QR precise position and square size')
    eq((cover_qr.crop_left, cover_qr.crop_right, cover_qr.crop_top, cover_qr.crop_bottom, cover_qr.rotation),
       (0, 0, 0, 0, 0), 'cover QR uncropped and unrotated')
    eq(cover_qr.element.xpath('./p:nvPicPr/p:cNvPr')[0].get('descr'), 'QR code: ' + WEBSITE,
       'cover QR alternative description has correct website URL')
    without_qr = deepcopy(after.slides[0].element)
    match = [node for node in without_qr.xpath('./p:cSld/p:spTree/p:pic')
             if node.xpath('./p:nvPicPr/p:cNvPr')[0].get('name') == 'Cover website QR code']
    eq(len(match), 1, 'cover has one matching QR picture in slide XML')
    match[0].getparent().remove(match[0])
    eq(without_qr.xml, before.slides[0].element.xml, 'entire cover XML unchanged after removing authorized QR')

    with ZipFile(before_path) as oldzip, ZipFile(after_path) as newzip:
        oldparts, newparts = ordered_parts(oldzip), ordered_parts(newzip)
        eq(len(newparts), 18, 'resolved presentation order contains 18 pages')
        for index, (oldpart, newpart) in enumerate(zip(oldparts, newparts), 1):
            if index not in (1, 11):
                eq(oldzip.read(oldpart), newzip.read(newpart), f'page {index}: exact unchanged slide XML')
            expected_relationships = relationship_payloads(oldzip, oldpart)
            if index == 1:
                expected_relationships[(NS['r'] + '/image', 'internal', digest(qr_asset))] += 1
            eq(relationship_payloads(newzip, newpart), expected_relationships,
               f'page {index}: resolved media/layout/notes/chart and external-link payloads')
        cover_rels = posixpath.join(posixpath.dirname(oldparts[0]), '_rels', posixpath.basename(oldparts[0]) + '.rels')
        old_rels = {rel.get('Id'): rel.attrib for rel in ET.fromstring(oldzip.read(cover_rels))}
        new_rels = {rel.get('Id'): rel.attrib for rel in ET.fromstring(newzip.read(cover_rels))}
        eq(set(old_rels).issubset(new_rels), True, 'cover retains all old relationship IDs')
        for rid, attributes in old_rels.items():
            eq(new_rels[rid], attributes, f'cover relationship {rid}: unchanged attributes')
        new_ids = set(new_rels) - set(old_rels)
        eq(len(new_ids), 1, 'cover adds only one QR image relationship')
        relationship = new_rels[next(iter(new_ids))]
        eq(relationship.get('Type'), NS['r'] + '/image', 'new cover relationship is an image')
        eq(relationship.get('TargetMode', 'Internal'), 'Internal', 'new cover QR relationship is internal')
        image_target = posixpath.normpath(posixpath.join(posixpath.dirname(newparts[0]), relationship['Target'])).lstrip('/')
        eq(image_target in oldzip.namelist(), True, 'cover reuses an existing package image part')
        eq(newzip.read(image_target), qr_asset, 'new cover image relationship resolves to exact website QR')
        eq(cover_qr.element.xpath('.//a:blip')[0].get('{' + NS['r'] + '}embed'), relationship['Id'],
           'cover QR picture references the authorized relationship')
        # This narrow save does not renumber package parts. Require every other
        # payload byte-identical, including notes, embeddings and relationships.
        eq(set(newzip.namelist()), set(oldzip.namelist()), 'no package parts added/removed/renumbered')
        for part in oldzip.namelist():
            if part not in {oldparts[0], oldparts[10], cover_rels}:
                eq(digest(newzip.read(part)), digest(oldzip.read(part)), f'exact package payload: {part}')

    old = {shape.shape_id: shape for shape in before.slides[10].shapes}
    new = {shape.shape_id: shape for shape in after.slides[10].shapes}
    allowed = set(range(157, 175))
    eq(set(old).issubset(new), True, 'all original slide-11 shapes retained')
    for sid, shape in old.items():
        eq(new[sid].name, shape.name, f'original shape {sid}: name')
        if sid not in allowed:
            eq(new[sid].element.xml, shape.element.xml, f'non-target shape {sid}: exact XML')
        if shape.has_text_frame:
            eq(new[sid].text, shape.text, f'original shape {sid}: unchanged wording')

    expected_rows = [
        ('Haushalte im Komplex mit E-Auto¹', '≈ 24'),
        ('Geteilte Ladepunkte (4 : 1)', '6'),
        ('E-Autos im Planfall', '24'),
        ('Strombedarf pro E-Auto und Jahr²', '2’600 kWh'),
        ('Abo pro Wohnung mit Ladezugang / Monat', 'CHF 55'),
        ('Installationskosten pro Wallbox³', 'CHF 1’950'),
    ]
    for row, (label, value) in enumerate(expected_rows):
        panel_id = 157 + row * 3
        y = 1.98 + row * .61
        eq(new[panel_id + 1].text, label, f'assumption row {row + 1}: label')
        eq(new[panel_id + 2].text, value, f'assumption row {row + 1}: value')
        eq(bounds(new[panel_id]), tuple(map(Inches, (5.20, y, 7.48, .54))), f'row {row + 1}: panel grid')
        eq(bounds(new[panel_id + 1]), tuple(map(Inches, (5.40, y + .035, 5.17, .47))), f'row {row + 1}: label grid')
        eq(bounds(new[panel_id + 2]), tuple(map(Inches, (10.69, y + .035, 1.77, .47))), f'row {row + 1}: value grid')
        eq(new[panel_id + 2].text_frame.paragraphs[0].alignment, PP_ALIGN.RIGHT, f'row {row + 1}: right-aligned value')

    added = [shape for sid, shape in new.items() if sid not in old]
    eq(len(added), 68, 'exact editable illustration object count')
    eq(all(shape.name.startswith(PREFIX) for shape in added), True, 'new shapes explicitly namespaced')
    eq(all(shape.shape_type != 13 for shape in added), True, 'illustration is editable native shapes, not bitmap')
    labels = ['270', 'Wohnungen', '70 %', 'mit Parkplatz', '12 %', 'mit E-Auto', 'Tiefgarage · 6 Ladepunkte']
    eq(Counter(shape.text for shape in added if shape.has_text_frame and shape.text), Counter(labels),
       'only authorized factual diagram labels added')
    by_name = {shape.name.removeprefix(PREFIX): shape for shape in added}
    eq(len(by_name), len(added), 'unique illustration shape names')
    eq(len([name for name in by_name if name.startswith('window ')]), 25, '25 schematic windows')
    eq(bounds(by_name['illustration panel']), tuple(map(Inches, (.65, 1.98, 4.35, 3.59))), 'illustration left panel grid')
    eq(bounds(by_name['building']), tuple(map(Inches, (1.02, 2.28, 2.17, 2.43))), 'building geometry')
    eq(bounds(by_name['garage']), tuple(map(Inches, (.91, 4.71, 3.83, .59))), 'garage below building')
    chargers = [name for name in by_name if name.startswith('charger ') and name[len('charger '):].isdigit()]
    eq(set(chargers), {f'charger {i}' for i in range(1, 7)}, 'exactly six charging points')
    for i in range(6):
        eq(bounds(by_name[f'charger {i + 1}']), tuple(map(Inches, (1.14 + i * .58, 4.89, .25, .30))),
           f'charger {i + 1}: common garage baseline and spacing')
        eq(all(name in by_name for name in [f'charger supply {i + 1}', f'charger display {i + 1}',
                                           f'cable side {i + 1}', f'cable base {i + 1}']), True,
           f'charger {i + 1}: display, supply and cable remain visible native objects')
    for shape in added:
        eq(shape.left >= Inches(.65) and shape.top >= Inches(1.98)
           and shape.left + shape.width <= Inches(5.0) + 1
           and shape.top + shape.height <= Inches(5.57) + 1, True,
           f'{shape.name}: stays inside illustration panel')

    old_manifest = json.loads((args.baseline / 'presentation-data.json').read_text())
    manifest = json.loads((args.root / 'presentation-data.json').read_text())
    revision = digest(after_path.read_bytes())[:12]
    eq(manifest['revision'], revision, 'export revision matches final PowerPoint')
    eq(manifest['pdfPageCount'], 18, 'manifest export page count')
    eq(len(manifest['slides']), 16, 'manifest numbered slide count')
    for key in ('slides', 'supplementPages'):
        eq(len(manifest[key]), len(old_manifest[key]), f'{key}: preserved count')
        for previous, page in zip(old_manifest[key], manifest[key]):
            for field in previous:
                if field not in ('image', 'text'):
                    eq(page[field], previous[field], f"page {page['pdfPage']}: unchanged manifest {field}")
            slide = after.slides[page['pdfPage'] - 1]
            texts = []
            for shape in walk(slide.shapes):
                if shape.has_text_frame and shape.text.strip():
                    texts.append(shape.text)
                if shape.has_table:
                    texts.extend(' · '.join(cell.text for cell in row.cells) for row in shape.table.rows)
            eq(page['text'], texts, f"page {page['pdfPage']}: exact accessible transcript")
            eq(page['image'], previous['image'].split('?')[0] + '?v=' + revision,
               f"page {page['pdfPage']}: artwork URL carries final revision")
    pdf_info = subprocess.check_output(['pdfinfo', str(after_path.with_suffix('.pdf'))], text=True)
    eq(next(line.split(':', 1)[1].strip() for line in pdf_info.splitlines() if line.startswith('Pages:')), '18',
       'native PDF has 18 pages')
    for extension in ('png', 'svg'):
        old_files = {p.name: p for p in (args.baseline / 'slides').glob('*.' + extension)}
        new_files = {p.name: p for p in (args.root / 'assets/slides').glob('*.' + extension)}
        eq(set(new_files), set(old_files), f'{extension}: no artwork omitted or added')
        eq(len(new_files), 18, f'{extension}: one image per native page')
        for name, path in old_files.items():
            same = digest(new_files[name].read_bytes()) == digest(path.read_bytes())
            eq(same, name not in {f'slide-01.{extension}', f'slide-11.{extension}'},
               f'{name}: only cover and slide 11 artwork change')
    print(f'PASS {checks} house/cover fidelity checks: six editable chargers, one exact cover website QR; all other page artwork unchanged.')


if __name__ == '__main__':
    main()
