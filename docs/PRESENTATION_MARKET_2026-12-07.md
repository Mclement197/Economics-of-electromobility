# Market slides 5–7 — 7 December 2026

Mathis requested the content of slides 5–7 from the newly attached
`Voltoshare Slides Final.pdf`, keeping the current website presentation design.
The mapping is **source PDF page = displayed slide = native PDF/PPTX page**
for 5, 6 and 7. No other slides, slide order, or financial inputs change.

## Content and design contract

- Slide 5: Zug population, housing, rental share, passenger cars and three
  reasons for selecting the canton, including the exact source qualification.
- Slide 6: Swiss/Zug EV shares, new registrations, estimated 9’800 EVs and WWZ.
- Slide 7: only the two supplied market tiers (40’000 / CHF12m and
  12’000 / CHF3.6m), CHF25 assumption and the supplied notes.
- Existing forest-green/warm-white palette, font, title/footer geometry and
  logos retained. All replacement text, cards and table-like rows are native
  editable PowerPoint objects. The input PDF's different styling is not copied.
- The PDF's CHF25 market-sizing assumption does **not** replace the later
  Papieri case's CHF55 subscription per household with access. The calculator,
  case, appendix, cover QR, house illustration and roadmap remain untouched.
- Exact supplied source lines, including “siehe Anhang”, are retained. This
  update is not fresh statistical research or a revision of the appendix;
  no unprovided source URLs or third market tier were invented.

## Provenance and reproducibility

Frozen pre-edit release and the private input PDF are kept outside public roots:
`~/.local/state/voltoshare/market-baseline-2026-12-07/`.

- Baseline PPTX SHA-256:
  `2c52650966f899ed7d719e0159b575d8fefba4211ba16b9f1c40bef9f5b4bd65`.
- Supplied PDF SHA-256:
  `18d9c328790eafb25a76c106a97d35cfe824e9819ab5d029876b0ad4704ebac8`.
- `scripts/presentation_market_update.py` applies only this authorized update
  to that verified baseline. The full historical builder also calls it last,
  but the historical passes were **not replayed** for this release.
- `presentation-data.json.contentUpdates` records the new PDF hash and explicit
  three-page mapping, without falsely relabelling the rest of the deck.
- Only slide parts 5–7, their three note parts, and the three cached Office
  title-list entries may differ. The remaining package payloads and 15 other
  native page artworks must remain byte-identical to the baseline.

```sh
/tmp/voltoshare-update-venv/bin/python scripts/presentation_market_update.py \
  ~/.local/state/voltoshare/market-baseline-2026-12-07/VoltoShare-Praesentation.pptx \
  website-src/downloads/VoltoShare-Praesentation.pptx
/tmp/voltoshare-update-venv/bin/python scripts/export-presentation.py \
  --office /tmp/volto-lo/root/usr/lib/libreoffice/program/soffice
/tmp/voltoshare-update-venv/bin/python tests/presentation-market-fidelity.py
/tmp/voltoshare-update-venv/bin/python tests/papieri-content.py
python3 scripts/build-website.py
SCREENSHOTS=1 node tests/presentation-layout-browser.mjs
CHECK_DOWNLOADS=1 node tests/papieri-presentation-browser.mjs
```

The independent market gate supersedes the old unchanged-content alignment/
house gates for this editorial change; those historical gates intentionally
expect the earlier market wording. `BASELINE` can override its private baseline
directory and `--root` can select a staging/deployed artifact directory.

PDF and browser artwork come from the same native LibreOffice Impress render,
not a recreated HTML slide. The complete deck remains 16 numbered slides and
18 export pages (including the two unnumbered finance supplements).

## Verification and publication

- Final revision: `785910e4d9da`.
- 753 independent source/PPTX/PDF/transcript/preservation checks passed;
  Papieri content, numbering and original-image checks also passed.
- Public browser: 181 complete-deck layout/navigation checks and 148 Papieri
  interaction/download checks passed at
  `https://website-electromobility.mclement.ch`.
- All 18 public PNGs, the manifest, PDF and PPTX were fetched over public HTTPS
  and matched the reviewed local files byte-for-byte. A fresh browser verified
  that origin, rendered slides 5–7, and checked the mobile reading transcript.
- Native slides 5–7 and sequential whole-deck browser captures were reviewed.
  Long metric/row labels received adequate space before publication. Temporary
  review captures were removed after inspection.
- Website-only deployment; both website and tenant-app services stayed active.
  No calculator, app, service configuration, DNS or tunnel changes.
- Rollback: `~/.local/state/voltoshare/releases/website-20261207T095242897988Z`.
