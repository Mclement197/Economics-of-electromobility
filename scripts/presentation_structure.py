"""Presentation scope: December PDF plus authorized 3 December Papieri revision.

sourceNumber identifies the original editable template slide, not a PDF page.
sourcePdfPage identifies the corresponding page in the new supplied PDF. Only
its first 15 VoltoShare pages update the corresponding existing website slides.
The Roadmap, Papieri finance step and two export sheets remain.
LEGACY_PAGES drives historical layout passes; PAGES removes the obsolete case.
The absent charging-use slide and unrelated tourism appendix stay excluded.
"""
LEGACY_SOURCE_ORDER = [1, 2, 3, 4, 5, 6, 7, 9, 10, 11, 12, 14, 15, 8, 16, 17]
SOURCE_PDF_PAGES = list(range(1, 16))
PDF_BY_SOURCE = dict(zip([1,2,3,4,5,6,7,9,10,11,12,14,15,16,17], SOURCE_PDF_PAGES))
FINANCE_NUMBER = 13
PAGES = []
for source in LEGACY_SOURCE_ORDER:
    source_pdf_page = PDF_BY_SOURCE.get(source)
    number = len([p for p in PAGES if p['number'] is not None]) + 1
    PAGES.append({'sourceNumber': source, 'sourcePdfPage': source_pdf_page, 'number': number, 'kind': 'slide'})
    if source == 14:
        PAGES.extend([
            {'sourceNumber': None, 'sourcePdfPage': None, 'number': FINANCE_NUMBER, 'kind': 'finance'},
            {'sourceNumber': None, 'sourcePdfPage': None, 'number': None, 'kind': 'finance-assumptions'},
            {'sourceNumber': None, 'sourcePdfPage': None, 'number': None, 'kind': 'finance-details'},
        ])
for i, page in enumerate(PAGES, 1):
    page['pdfPage'] = i
# December 3: discard the obsolete Zurich calculation (source 14), keep Papieri.
LEGACY_PAGES = [dict(page) for page in PAGES]
SOURCE_ORDER = [n for n in LEGACY_SOURCE_ORDER if n != 14]
SOURCE_PDF_PAGES = [PDF_BY_SOURCE[n] for n in SOURCE_ORDER if PDF_BY_SOURCE.get(n)]
PAGES = [dict(page) for page in PAGES if page['sourceNumber'] != 14]
number = 0
for i, page in enumerate(PAGES, 1):
    page['pdfPage'] = i
    if page['number'] is not None:
        number += 1
        page['number'] = number
FINANCE_NUMBER = 12
SLIDES = [page for page in PAGES if page['number'] is not None]
SUPPLEMENTS = [page for page in PAGES if page['number'] is None]


def artwork_names(pages=PAGES):
    """All and only the public derivatives required by the active deck."""
    return {f"{('slide-%02d' % page['number']) if page['number'] is not None else page['kind']}.{ext}"
            for page in pages for ext in ('svg', 'png')}


def validate_manifest(manifest):
    """Reject stale slide sets/hidden slides before building or publishing."""
    for key, expected in [('includedSourceSlides', SOURCE_ORDER),
                          ('templateSourceSlides', SOURCE_ORDER),
                          ('includedSourcePdfPages', SOURCE_PDF_PAGES),
                          ('sourceType', 'pdf'), ('pdfPageCount', len(PAGES))]:
        if manifest.get(key) != expected:
            raise ValueError(f'Presentation manifest has incorrect {key}')
    for key, expected in [('slides', SLIDES), ('supplementPages', SUPPLEMENTS)]:
        actual = manifest.get(key, [])
        if len(actual) != len(expected):
            raise ValueError(f'Presentation manifest has incorrect {key} count')
        for item, page in zip(actual, expected):
            if any(item.get(field) != value for field, value in page.items()):
                raise ValueError(f'Presentation manifest has incorrect page mapping: {key}')
            if item.get('hidden') is not False:
                raise ValueError('Hidden slides must not be included in presentation exports')
            name = f"slide-{page['number']:02d}" if page['number'] is not None else page['kind']
            if not item.get('image', '').startswith(f'/assets/slides/{name}.png?v='):
                raise ValueError('Player must use the stable PNG derivatives')


def project_text(value):
    return value.replace('Gruppe 1 - FlexRide', 'VoltoShare').replace('FlexRide', 'VoltoShare')
