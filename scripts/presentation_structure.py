"""Explicit editorial scope authorized by Mathis on 28 November 2026.

Source numbers identify immutable original slides. Display numbers identify the
website sequence. PDF pages additionally include two unnumbered finance sheets.
"""
SOURCE_ORDER = [1, 2, 3, 4, 5, 6, 7, 9, 10, 11, 12, 14, 15, 8, 16, 17]
FINANCE_NUMBER = 13
PAGES = []
for source in SOURCE_ORDER:
    number = len([p for p in PAGES if p['number'] is not None]) + 1
    PAGES.append({'sourceNumber': source, 'number': number, 'kind': 'slide'})
    if source == 14:
        PAGES.extend([
            {'sourceNumber': None, 'number': FINANCE_NUMBER, 'kind': 'finance'},
            {'sourceNumber': None, 'number': None, 'kind': 'finance-assumptions'},
            {'sourceNumber': None, 'number': None, 'kind': 'finance-details'},
        ])
for i, page in enumerate(PAGES, 1):
    page['pdfPage'] = i
SLIDES = [page for page in PAGES if page['number'] is not None]


def project_text(value):
    return value.replace('Gruppe 1 - FlexRide', 'VoltoShare').replace('FlexRide', 'VoltoShare')
