# Papieri house illustration — 6 December 2026

Mathis requested a layout similar to his reference screenshot, including the
small apartment building. Mapping: original source slide 12 → displayed slide
11 → physical PDF/PPTX page 11.

The left panel now contains an editable flat-roof building, schematic windows,
270 / 70 % / 12 % callouts and a garage with six individual wallboxes. The six
existing assumption rows are compacted on the right. The reference supplies
layout inspiration only: current 2’600 kWh, CHF 55 and CHF 1’950 values remain;
the old screenshot's financial assumptions are not restored.

## Preservation and reproducibility

- Frozen latest verified baseline:
  `~/.local/state/voltoshare/house-baseline-2026-12-06/`.
- Baseline SHA-256:
  `1fbdfb11b70a75499338cd84d9b6fb03eadc22cb9e262f806ceaba4855df20fa`.
- Output/export revision: `5927feaaa02e`.
- Apply only `presentation_papieri_house.apply` to that baseline for this narrow
  release. The full builder also invokes it after alignment and the Q&A QR;
  historical passes were not replayed on the released deck.
- Existing slide-11 objects 157–174 may change geometry/formatting, not wording.
  All other existing shapes, including title, subtitle, footnotes, sources and
  footer, remain XML-identical. New objects use the `Papieri house · ` prefix.
- Only `ppt/slides/slide11.xml` differs among PPTX package payloads. All other
  slide XML, notes, images, chart data and relationships remain byte-identical.
- All 17 unaffected page PNG/SVG exports are byte-identical. The PDF and browser
  artwork come from the same native LibreOffice Impress render of the final PPTX.
- 713 independent house-fidelity assertions, 251 alignment/content assertions
  and the Papieri content/numbering checks passed. Native slide 11 passed two
  visual reviews with no clipping, overlap or unreadable rows.

## Commands

Use a working python-pptx environment and a complete Impress runtime. On this
host `/tmp/voltoshare-update-venv/bin/python` works; the older redesign venv is
incomplete. `/usr/bin/libreoffice` lacks Impress; the isolated renderer is
`/tmp/volto-lo/root/usr/lib/libreoffice/program/soffice`.

```sh
python scripts/export-presentation.py --office /path/to/complete/soffice
python tests/presentation-house-fidelity.py
python tests/presentation-alignment-fidelity.py
python tests/papieri-content.py
python3 scripts/build-website.py
SCREENSHOTS=1 node tests/presentation-layout-browser.mjs
CHECK_DOWNLOADS=1 node tests/papieri-presentation-browser.mjs
```

The house-only revision passed 181 staging layout checks (sequential playback
at 1280×720 and 1440×900 plus mobile/tablet checks) and 148 presentation/download
checks. Captures of the complete playback and slide 11 were visually reviewed.

## Cover QR follow-up in the same conversation

Mathis additionally requested the website QR on slide 1. The same existing PNG
is placed at x=.9, y=4.2, width=height=2.1 inches, over the bottom-left of the
opening photograph, clear of the charger and team names. Original objects are
not moved or edited, and the Q&A QR is retained. The native render decodes to
`https://website-electromobility.mclement.ch/`.

- Frozen house-only deck: `~/.local/state/voltoshare/cover-qr-baseline-2026-12-06/`.
- Final combined output revision: `2c52650966f8`.
- Helper: `presentation_qa_qr.apply_cover`; called last by the full builder.
- The combined fidelity gate allows only slide 1 plus its added image
  relationship and slide 11 to differ from the original roadmap baseline.
  All existing cover objects remain exact, and the QR reuses the existing
  image payload. All other 16 page artworks remain byte-identical.

## Final verification and publication

- Combined release: 760 independent house/cover fidelity assertions and 254
  alignment/content assertions passed, plus Papieri content/numbering checks.
- Final staging browser playback to slide 11 and exact manifest, artwork and
  PDF/PPTX download hashes passed. The cover QR decoded from the browser capture.
- Public HTTPS manifest, both changed PNGs and PDF/PPTX downloads match the
  verified local files byte-for-byte. A fresh public browser rendered the cover
  and slide 11; the cover QR decoded to the website URL from that capture.
- Both website and app services remained active; website-only replacement,
  no service, app, tunnel or DNS changes.
- Final rollback copy:
  `~/.local/state/voltoshare/releases/website-20261206T144121905060Z`.
- Temporary review screenshots were removed after visual inspection.
