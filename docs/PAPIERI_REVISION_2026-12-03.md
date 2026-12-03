# Zug / Papieri revision — 3 December 2026

## Scope and unresolved references

User supplied an explicit change list. Updated former website slides 5–7, 11,
13–14, and the source appendix. Deleted former slide 12 (obsolete Zürich/60-flat
calculation). The resulting sequence has 16 numbered slides and 18 export pages;
Papieri finance is now 12, benefits 13, Roadmap 14, Q&A 15, sources 16. Two finance
supplements remain unnumbered. Header/footer styling is retained.

Slide 4's “see PowerPoint” and slides 8–10's “according to Robin” have no new
attached source. Only the November PPTX and December1 PDF were found. These four
slides remain unchanged pending the actual revisions. In particular, preserve
slide 10's original image exactly, as previously requested. Do not claim this
missing-source portion complete.

## Numerical reconciliation

- 270 ×70% ×12% =22.68 expected EV households (approximately23). Planning capacity
 is rounded up to a full group:24 households, six chargers at4:1. This distinction
 is explicit, not a claim that22.68 rounds arithmetically to24.
- 2,600kWh per EV/year =13,000km ×20kWh/100km; baseline assumes100% charged at home.
- CHF55 monthly subscription applies only to each participating household.
- CHF1,950 per wallbox includes hardware and one-time cabling. The former separate
 CHF950 hardware charge is removed. Six units cost CHF11,700.
- Illustrative CHF60/month rent increment applies only to participating households.
 Landlord net =24 ×(60−55) ×12 =CHF1,440/year before other landlord costs.
- At 21.15+7 =28.15Rp/kWh, annual energy per resident is CHF731.90. The external
 comparison at assumed50Rp/kWh costs CHF1,300. Including CHF720/year access rent,
 VoltoShare totals CHF1,451.90: CHF151.90 more, not overall cheaper.
- Provider annual operating cash CHF17,831.52, EBIT CHF16,661.52; simplified payback
 0.656years. These are conditional model results, not an offer or profit guarantee.

Shared engine: website-src/finance-model.mjs. Native financial pages and the
benefits slide derive their values from it. Compact presentation allows only
Papieri; standalone finance retains the historical Zürich scenario. The changed
schema uses a new local-storage version so old wallbox assumptions do not leak in.

## Evidence

Exact links are in scripts/presentation_papieri_revision.py (SOURCES), the source
appendix's clickable entries and speaker notes, and the finance interface.
They were recovered from the supplied HTML calculator in the private November24
ZIP, not newly certified as current prices. Sources: Bluewin/Energie Reporter
(Zug11.9%), Cham Properties presentation (270 first-phase apartments), WWZ2027
21.15Rp electricity, SVIT billing guidance. Parking, driving, usage, installation,
subscription, rent, public50Rp comparator and rollout scenarios are team assumptions.
The slide7 rollout illustrates1/3/6 Papieri-sized sites; it does not extrapolate
renter-person shares into a fabricated regional apartment total.

## Rebuild and acceptance

The historical design pipeline is preserved using LEGACY_PAGES, then the new
presentation_papieri_revision.py pass updates authorized slides and removes the
obsolete case. PAGES is the active16/18 mapping for export/deploy validation.
Historical December fidelity tests target superseded content; use:

```sh
node --test website-src/calculator.test.mjs website-src/finance-model.test.mjs
/tmp/volto-redesign-venv/bin/python scripts/build-presentation.py
/tmp/volto-redesign-venv/bin/python scripts/export-presentation.py --office /tmp/volto-lo/root/usr/lib/libreoffice/program/soffice
/tmp/volto-redesign-venv/bin/python tests/papieri-content.py
python3 scripts/build-website.py
CHECK_DOWNLOADS=1 node tests/papieri-presentation-browser.mjs
```

Inspect rendered changed slides and finance supplements before deployment. Website
only; resident app data, original source deck and received brand kit are untouched.

## Verified release

- 28 calculator/model unit tests passed.
- Native acceptance passed: 16/18 mapping, corrected content, page numbering,
  exact original slide-10 image and XML-identical untouched slides 1–4 and 8–10.
- 148 staging browser checks passed, including mobile reading, all navigation,
  edited/reset model parity, print pages and byte-identical PDF/PPTX downloads.
- Changed slides and both finance supplements visually reviewed. Corrected two
  text wraps; reviewed the rendered live finance view as well.
- Published revision: `b8e6ea48c41e`. Website-only deployment retains rollback
  `~/.local/state/voltoshare/releases/website-20261203T205413791611Z`.
- Pending scope: updated slide-4 PowerPoint and Robin's slide-8–10 instructions.

- All 148 public-site browser checks also passed, including exact download bytes.
