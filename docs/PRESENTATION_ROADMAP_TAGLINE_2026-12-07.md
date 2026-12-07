# Roadmap Phase 2 alignment and tagline — 7 December 2026

Mathis's annotated screenshot requests cleaner Phase 2 text alignment and
“Das «Airbnb» für private Ladestationen und Parkplätze”.

Mapping: **source slide 8 → displayed slide 14 → PDF/PPTX page 16**.
Only existing text objects **37 and 38** change:

- Add the missing spacing after the Phase 2 separator.
- Center both text boxes in the existing pale-green band at y4.635", h0.29".
- Align the caption column with Phase 1 (x7.54", width4.92").
- Add “private” to the caption, retaining 14pt/12.5pt fonts and current colours.
- Retain all other shapes, slides, notes, media and package payloads exactly.
  Neither the title nor title metadata changes. Do not add notes.

The frozen baseline is
`~/.local/state/voltoshare/roadmap-tagline-baseline-2026-12-07/`.
Its PPTX SHA-256 is
`785910e4d9dadc4ab2ead47d9e5165f6ca297338491040e17ba52f71ff51e70f`.
Final revision: `a493f14a26e3`.

`align_roadmap_phase_two` in `scripts/presentation_alignment.py` is also called
by the full build. For this narrow release, apply only that function to the
frozen final deck; do not replay historical passes.

```sh
/tmp/voltoshare-update-venv/bin/python scripts/update-roadmap-tagline.py \
  ~/.local/state/voltoshare/roadmap-tagline-baseline-2026-12-07/VoltoShare-Praesentation.pptx \
  website-src/downloads/VoltoShare-Praesentation.pptx
/tmp/voltoshare-update-venv/bin/python scripts/export-presentation.py \
  --office /tmp/volto-lo/root/usr/lib/libreoffice/program/soffice
/tmp/voltoshare-update-venv/bin/python tests/presentation-roadmap-tagline-fidelity.py
python3 scripts/build-website.py
```

The new independent gate supersedes the earlier market-release unchanged-slide
check for this authorized Roadmap edit. It preserves that release's market
slides and all other slides byte-for-byte, while allowing only these two
Roadmap objects. PDF and browser images share the native Impress export.

## Verification and publication

- 131 independent preservation/content/export checks and the existing Papieri
  content/numbering checks passed. Only `ppt/slides/slide16.xml` differs;
  17 other native page artworks remain byte-identical.
- 181 full-deck browser layout/navigation checks passed, including mobile and
  tablet reading views. Native and browser Roadmap renders were visually
  reviewed independently; no clipping or overlap, full tagline on one line.
- A fresh browser at `https://website-electromobility.mclement.ch` verified
  Roadmap playback and mobile reading text. Manifest, all18 PNGs and PDF/PPTX
  downloads match the reviewed local bytes (revision `a493f14a26e3`).
- Website-only deployment; both services active. Rollback copy:
  `~/.local/state/voltoshare/releases/website-20261207T101009878797Z`.
- Temporary review captures removed after inspection.

## One-word grammar follow-up

Mathis subsequently requested “funktioniert” instead of “funktionieren” in
the Pilot description. Apply only `correct_roadmap_pilot` from
`scripts/presentation_alignment.py` to the frozen latest deck at
`~/.local/state/voltoshare/roadmap-grammar-baseline-2026-12-07/`.
The full build also applies this correction. Final revision: `76cb511ec283`.

The allowed delta is exactly one word in existing Roadmap object55; all other
objects and package parts remain exact. The earlier two-object gate describes
the previous revision and intentionally does not permit this subsequent edit.
Verification compares the slide XML with only that literal substitution, the
whole manifest with only the word/cache revision replaced, and unchanged
artwork for all17 other pages. PDF, browser artwork and downloads are regenerated
from the same native Impress export and checked against the public website.
