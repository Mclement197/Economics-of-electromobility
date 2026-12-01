# Presentation-design refresh — 1 December 2026

## Scope and design authority

Mathis requested a design-only redo of the current website presentation using
[aaronvanston/skills-presentations: presentation-design](https://github.com/aaronvanston/skills-presentations/blob/main/skills/presentation-design/SKILL.md).
The requested skill was read from its raw GitHub source. Its dark-first,
high-contrast, regular-weight typography and scale-led hierarchy are applied to
the existing VoltoShare identity: graphite, forest green, pale-green accents,
Liberation Sans and the supplied logos. The requested dark treatment intentionally
supersedes the earlier light slide canvas; unrelated section hues and decorative
gradients were not needed. Original brand-kit files remain untouched.

No content changes are authorized or made. The 17-step website sequence, 19-page
exports (two unnumbered financial supplements), exact wording, figures, portraits,
notes, tables and native chart data remain. Existing apparent inconsistencies
between the supplied cases/sources are deliberately not edited. The financial
model, controls, routes, and standalone finance page are unchanged.

## Reproducible design-only pass

`scripts/presentation_design_refresh.py` restyles the original editable objects
as the final pass in `scripts/build-presentation.py`. It changes fills, strokes,
fonts, geometry, crop framing and emphasis, not text or chart data. Original
pictures remain in the package, including the earlier reversible portrait layers.
White footer logos cover old light-background logo layers. No flattened slide
images replace the editable PowerPoint text/tables/charts.

The same native LibreOffice Impress PDF produces website artwork. The interactive
finance slide uses deck-scoped CSS in `website-src/presentation.css`; its labels,
inputs, model and values stay intact. This is an Impress render check, not a
claim of Microsoft PowerPoint desktop validation.

The previous approved deck is frozen privately at
`~/.local/state/voltoshare/design-baseline-2026-12-01/VoltoShare-Praesentation.pptx`:
SHA-256 `db1f180863d80951d9b5c4d58ae422cc56e46c4e4cdd6c304e3390ad314ced1b`.
Its PDF and a hash manifest are alongside it. These private sources are not
published by the website.

```sh
/tmp/volto-redesign-venv/bin/python scripts/build-presentation.py
python3 tests/presentation-design-fidelity.py --pptx-only
/tmp/volto-redesign-venv/bin/python scripts/export-presentation.py --office /tmp/volto-lo/root/usr/lib/libreoffice/program/soffice
python3 tests/presentation-design-fidelity.py
python3 scripts/build-website.py
node tests/interactive-presentation-browser.mjs
node tests/presentation-reliability-browser.mjs
```

The independent design checker reads OOXML directly, without importing design
code. It compares all text/paragraphs, tables, notes, native chart caches/formulas,
embedded workbook content, hidden flags and original image occurrences against
the frozen approved December deck. It also checks the website transcript and
page mapping, revisioned artwork, PDF page count and selectable source text.
Empty new decoration frames are not content; original whitespace is preserved.
Embedded-workbook ZIP timestamps and created/modified metadata may differ on a
rebuild, but sheet content and other package members may not. The older December
checker hardcodes portrait positions from the previous design and is therefore
not the design-only acceptance gate.

## Visual review

Every native page was inspected at full size. Review found and corrected a
wrapped market metric, duplicate/poorly positioned bar rules, section dividers
against hardware-slide headings, and an opaque chart covering its heading.
The live finance view and both supplemental panels were inspected in Chromium.
Final browser regression and delivery results are recorded below.

## Final verification and delivery

- 298 independent design-only fidelity checks passed against the frozen approved
  December deck, including native data, notes, images, browser transcript and PDF.
- 223 presentation/browser checks passed, including mobile reading at 360/768 px
  and exact download bytes.
- 932 fullscreen reliability checks passed at 1280, 1366 and 1920 px in both
  native and fallback fullscreen, with forward/backward playback and live finance.
- 26 financial/calculator unit tests passed; no financial-model changes.
- All 19 native pages visually reviewed; an independent final review of the
  previously affected hardware/chart/finance pages found no clipping or overlap.
- Published revision: `3aa964626d9e`. The public presentation HTML, manifest,
  deck CSS, PDF and PPTX match the deployed local files byte-for-byte.
- PDF SHA-256: `5fada48483a986ca1b6b6631244af98c80fd7873be117e0d06a0f21c38c998bb`.
- PPTX SHA-256: `3aa964626d9e802836cf2254ad1c2175799f62f1027931e6614747ff15dae7f0`.
- Website-only deployment kept rollback at
  `~/.local/state/voltoshare/releases/website-20261201T100032072380Z`.
  Both existing services remain active; app, DNS and tunnel configuration unchanged.
