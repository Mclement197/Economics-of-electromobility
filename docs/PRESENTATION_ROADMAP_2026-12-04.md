# Roadmap quarter-label spacing — 4 December 2026

Mathis requested cleaner quarter typography/alignment on Roadmap.
Mapping: original source slide 8 → displayed slide 14 → PDF/PPTX page 16.

The labels already shared a baseline, but their Q descenders nearly touched
the square timeline nodes. All five now use a common 0.30-inch, vertically
centred single-line box at y=2.48 inches, with 14pt Liberation Sans Bold and
single line spacing. Left edges still match their milestone headings. Exact
wording, timeline nodes and all other slide elements remain unchanged.

- Frozen baseline: `~/.local/state/voltoshare/roadmap-baseline-2026-12-04/`.
- Baseline PPTX SHA-256: `39de306dbd29ae95d49f2a64ba7fcc0c6994ed4e87978ff6853c5d53e086f913`.
- New PPTX / export revision: `1fbdfb11b70a`.
- The current release applies only `align_roadmap_quarters` to the frozen
  final deck. The full builder invokes the same helper in its alignment pass;
  historical design passes were not replayed on the released deck.
- Only `ppt/slides/slide16.xml` differs inside the PPTX ZIP. Within it only
  the five quarter-label shapes differ. All other package payloads, including
  images, chart data, notes and relationships, are byte-identical.
- All 17 unaffected native PNG/SVG page renders are byte-identical.
- 250 independent alignment/content/geometry/revision/transcript assertions
  and the existing Papieri content/numbering/artwork checks passed.
- The updated native LibreOffice Impress render passed two visual reviews:
  clear marker separation, common label baseline, no wrap or clipping.

PDF and browser artwork are regenerated from the same editable PPTX.

## Browser and publication verification

- 181 staging layout assertions passed, with forwards/backwards playback at
  1280×720 and 1440×900 and mobile/tablet checks. Roadmap fullscreen captures
  at both desktop sizes were visually reviewed.
- 148 staging presentation assertions passed, including PDF/PPTX downloads.
- Public HTTPS manifest, Roadmap artwork and downloaded PDF/PPTX bytes match
  the reviewed local files. A fresh public fullscreen capture passed review.
- Website-only deployment; website and tenant-app services remain active.
- Rollback: `~/.local/state/voltoshare/releases/website-20261204T101402921550Z`.
