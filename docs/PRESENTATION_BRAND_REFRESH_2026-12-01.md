# Brand-led presentation recomposition — 1 December 2026

## User correction and scope

Mathis rejected the earlier dark-first design as looking like a background-only
change and explicitly requested a more modern, fresh presentation that follows
the project's own guidelines. This correction supersedes the dark-first visual
direction in `PRESENTATION_DESIGN_RELEASE_2026-12-01.md`.

The canonical VoltoShare kit and editable starter guide this revision: warm white,
forest green, ink, white and pale-green surfaces; regular/bold Liberation Sans;
generous whitespace, clear numerical hierarchy and restrained brand assets.
No gradients, invented imagery or decorative lightning are introduced.

This is a composition change, not a recolour: adapt the existing native objects
into distinct editorial layouts for the cover, agenda, team, market statistics,
product diagrams, financial results, roadmap and closing. Keep exact wording,
figures, charts/workbooks, notes, original images and slide order. The original
approved content baseline remains frozen and independently checked. There are
still 17 numbered website steps and 19 export pages including two supplements.

The live finance slide receives corresponding white result surfaces, a green
annual-cashflow emphasis, a separated chart panel and clearer control grouping.
Its model, inputs, labels and interactions are unchanged. Its CSS is deck-scoped;
the standalone financial workbench and resident app are outside this change.

## Reproduction and acceptance

The final pass remains `scripts/presentation_design_refresh.py`, invoked by
`scripts/build-presentation.py`. Editable text, native tables and charts remain
native in PowerPoint. The same native Impress PDF supplies website artwork.
`tests/presentation-design-fidelity.py` compares against the original frozen
approved-content deck, not against the rejected cosmetic treatment. The check
also compares the business-model matrix's selected options against the approved
source: highlights encode choices and are content, not arbitrary decoration.
The added guard passed against the frozen source and correctly rejected five
changed choice states in the initial layout draft before those were restored.

The release requires a full native-page review, unchanged-content checks,
interactive/mobile browser checks and fullscreen regressions before publishing.
Final results and delivery hashes are recorded below after verification.

## Composition changes

- Cover: editorial masthead and wide concept photograph, preserving the charger
  and cable; the supplied white symbol sits on a forest-green tile.
- Agenda: six readable modules in a 3-by-2 layout, instead of the old split list.
- Team: paired portraits and names in a 3-plus-2 profile gallery, with image
  proportions preserved.
- Market: dominant metric blocks, compact statistical ledgers and horizontal
  funnel bands with a separate assumptions column.
- Product: enlarged parking schematic and horizontal stakeholder lanes, with
  original occupied/free states retained.
- Economics: separated result surfaces, an emphasized green annual result,
  larger native charts and aligned cost/revenue ledgers.
- Roadmap and closing: a clearer two-stage timeline and a green/light split Q&A.
- Sources and supplements: clean, aligned tables and paired reference columns.

## Authoring safeguards

Keep the named opaque `Brand canvas base` below all new layout panels and source
objects. Insert panels above this base; placing them below it makes white text
invisible even though semantic/PDF-text tests pass. The base also masks inherited
master artwork on finance pages, where `showMasterSp=0` alone is insufficient.
Preserve the meaning-bearing garage shapes and business-model selected choices;
clear only decoration. Audit the actual native render after each layout pass.

## Final verification

- 316 independent fidelity checks passed, including all original text, tables,
  notes, chart data/workbooks, image occurrences, matrix selections and PDF text.
- 26 financial/calculator unit tests passed.
- All 19 final native pages visually reviewed, including an independent review
  of pages 1–10. Original parking and business-model selection states verified.
- The 67 slide/chart/media package parts in the rebuilt release exactly match
  the visually reviewed v3 deck; no layout changes occurred after that review.

- 223 presentation/browser checks passed, including mobile reading and finance
  controls at 360/768/1440 px and exact download bytes.
- 932 fullscreen checks passed at 1280/1366/1920 px in native and fallback modes.
  All 17 sequential browser screenshots were inspected together; no missing or
  stale artwork appeared during playback.
- Published revision `5ae73b9b8e49`. Public HTML, manifest, deck CSS, PDF and PPTX
  were fetched and matched the deployed release byte-for-byte.
- PDF SHA-256: `ba83cc8261fd91d7efd7fb9a174428bbbd65b0e647e859efc00d51b5d47ebadb`.
- PPTX SHA-256: `5ae73b9b8e4901f7bc5f47479bd9df8c75142c9d6238dfcdfc889515922a9494`.
- Website-only deployment retained rollback at
  `~/.local/state/voltoshare/releases/website-20261201T104433412230Z`.
  No app, DNS, tunnel or service-configuration changes.
