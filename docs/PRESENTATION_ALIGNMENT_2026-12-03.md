# Full-deck alignment review — 3 December 2026

Mathis requested a full visual correction because the preceding content update
still had internal alignment/padding issues. This is cosmetic-only: all 16
numbered slides and two unnumbered finance supplements are in scope. No new
PowerPoint/Robin content was supplied; that separate content request remains open.

## Frozen baseline

Private baseline: `~/.local/state/voltoshare/alignment-baseline-2026-12-03/VoltoShare-Praesentation.pptx`

SHA-256: `b8e6ea48c41e4b78b2c5d69b72ee21bc27704d7d9538478645a0d7eac9c46112`.

Keep this baseline untouched. The final alignment pass runs after the historical
design and Papieri content passes. Never restyle an already aligned output as the
build input; use the established original-source pipeline.

## Initial audit, every native page

| Slide / page | Finding and correction |
| --- | --- |
| 1 | Inherited green decoration over photo; place its original object beneath the photo. Align cover masthead copy. |
| 2 | Agenda grid passes; preserve composition. |
| 3 | Equal two-line name slots, consistent ID/name spacing. |
| 4 | Centre all matrix cells vertically; protect the two-line subscription label from cell edge. |
| 5 | Raise card captions, equalise body-column font size and widths. |
| 6 | Same card-caption padding correction. |
| 7 | Align numerical amounts to a consistent right edge. |
| 8 | Separate caption from garage diagram; consistent internal card gutter and heading/body gaps. |
| 9 | Align taglines with headings; uniform list indentation without text changes. |
| 10 | Original image passes; retain every pixel, crop and proportion. |
| 11 | Shared row centre for assumption labels and values. |
| 12 | Financial chart/card interior gutters and quick-field alignment. |
| Finance assumptions | One row pitch across both tables; distinguish category rows. |
| Finance details | Consistent card gutters; separate footnotes, headings and footer. |
| 13 | Comparison row centres and landlord-panel bottom padding. |
| 14 | Aligned milestone hierarchy, dates above phase-two titles, consistent columns. |
| 15 | Reflow unchanged thank-you wording without orphaned short line. |
| 16 | Align citation label/body baselines. |

All literal wording, including the historical Roadmap Zürich label, remains
unchanged. This task does not silently reconcile editorial inconsistencies.

## Browser correction

Initial browser audit covered all 16 slides at 1280×720 and 1440×900 fullscreen.
The fixed 16:9 frames matched and had no page overflow. At 768px ordinary-page
width, navigation arrows overlapped the page number. At 360px the scaled live
finance slide needed a readable alternative. The <=1024px ordinary layout now
puts arrows outside the slide, exposes the finance reading mode and links to the
responsive standalone calculator. Desktop/fullscreen layout remains unchanged.

## Independent acceptance

`tests/presentation-alignment-fidelity.py` compares every page with the frozen
baseline: exact text-frame multiset, table cells, all chart data, speaker notes,
picture bytes/occurrence counts, external links and visibility. It separately
checks header/footer geometry, row pitch, original diagram cropping and exported
transcripts. This replaces the prior 'unchanged slide XML' gate only because
Mathis explicitly authorized cosmetic fixes on the entire deck.

```sh
/tmp/volto-redesign-venv/bin/python scripts/build-presentation.py
/tmp/volto-redesign-venv/bin/python scripts/export-presentation.py --office /tmp/volto-lo/root/usr/lib/libreoffice/program/soffice
/tmp/volto-redesign-venv/bin/python tests/presentation-alignment-fidelity.py
/tmp/volto-redesign-venv/bin/python tests/papieri-content.py
python3 scripts/build-website.py
SCREENSHOTS=1 node tests/presentation-layout-browser.mjs
CHECK_DOWNLOADS=1 node tests/papieri-presentation-browser.mjs
```

Review all native pages plus sequential full-viewport browser captures. Delete
temporary screenshot directories after review; preserve the final public artwork.

## Interrupted-run recovery

The latest editable deck had been saved at 22:34 after the first 22:29 export.
Recovery compared the PPTX package parts against the staging copy instead of
rebuilding the already-finished design. Outstanding changes were limited to the
cover decoration, slide 8 accent-rule lengths, the native slide 12 caption/chart
gutter and the finance-details footnote/table gap. Re-export from that saved
PPTX is required; the previous staging copy must not be published.

The independent acceptance test now fails explicitly when the manifest revision
does not match the final PowerPoint; it no longer silently skips transcript
checks in that situation.

## Final reviewed release

Revision: `344ab685199c`. All 16 numbered slides plus the two unnumbered finance
supplements were visually reviewed. The final native slide 12 caption has a
7.14pt clear vertical gap from the final axis tick. The final browser rehearsal
captured all 16 slides at 1280×720 and 1440×900 plus 360/768px reading layouts.
34 of 38 captures were pixel-identical to the reviewed first pass; the four
changed cover/product captures were inspected again. No remaining text clipping
or overlap was found. Content wording, figures, notes and picture bytes are
unchanged, including slide 10's original artwork.

Checks completed:

- 227 independent content, geometry, revision and transcript assertions.
- Papieri content, numbering and original-picture checks.
- 181 browser-layout assertions, including forwards/backwards playback and
  mobile controls outside the slide artwork.
- 148 staging browser assertions, including actual PDF/PPTX downloads.
- The same 148 assertions passed against the public HTTPS site; both downloaded
  files matched the reviewed local export bytes exactly.
- Native PDF footer glyphs: 16 sequential numbers, two unnumbered supplements.
- Website and tenant-app services remain active; only website files deployed.

Native rendering uses LibreOffice Impress; Microsoft PowerPoint desktop is not
available on this host. The editable PowerPoint remains the source for the PDF
and browser artwork.

Final file SHA-256:

- PDF: `f36f913edac22087ef0310c7073fa976f0804c0a6123ab528cfd83338ffbfa28`
- PPTX: `344ab685199c0116604c2c825f12d7562a6d7404f9a07445f808dc7075304236`

Deployment rollback: `~/.local/state/voltoshare/releases/website-20261203T214102152431Z`.
