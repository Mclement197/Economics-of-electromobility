# Roadmap Phase 2 alignment — 7 December 2026

The Roadmap's Phase 2 label/caption are centered in their band, with the caption
aligned to Phase 1 and the requested wording “Das «Airbnb» für private
Ladestationen und Parkplätze”. No other slide changes. Current revision:
`76cb511ec283` (including the follow-up correction “funktioniert” in the Pilot
description). See [verification](docs/PRESENTATION_ROADMAP_TAGLINE_2026-12-07.md).

# Market slides 5–7 — 7 December 2026

Slides 5–7 now use the exact content of Mathis's newly supplied PDF, preserving
the current warm-white/forest-green presentation design. All other slides and
the Papieri calculator remain unchanged. Market revision: `785910e4d9da`.
See [scope, provenance and verification](docs/PRESENTATION_MARKET_2026-12-07.md).

# Current Zug/Papieri revision — 3 December 2026

Slide 11 now pairs an editable apartment-building/charging-garage illustration
with the existing assumptions. See the [house-layout revision](docs/PRESENTATION_HOUSE_2026-12-06.md).
The [Q&A QR](docs/PRESENTATION_QR_2026-12-03.md) and
[Roadmap label spacing](docs/PRESENTATION_ROADMAP_2026-12-04.md) remain intact.
The opening slide also carries the website QR code, as requested on 6 December.
House/cover revision before the market update: `2c52650966f8`.

The active deck now has **16 numbered slides / 18 export pages**, with one
consistent Papieri case. Former slide12 was removed; finance is now slide12.
Slides4 and8–10 await the referenced updated PowerPoint/Robin material.
See [revision and verification](docs/PAPIERI_REVISION_2026-12-03.md). This supersedes the historical counts and
financial assumptions below.

# VoltoShare

A German-language public concept website for shared charging in rental apartment buildings. Built with static HTML, shared brand CSS and small native ES modules; Python 3 builds the pages without frontend dependencies. The separate tenant app is now an interactive, persistent fictional demo; see [tenant-app/README.md](tenant-app/README.md).

- Website: https://website-electromobility.mclement.ch/
- Resident app demo: https://app-electromobility.mclement.ch/
- [Project baseline](docs/PROJECT_BRIEF.md), [original proposal](docs/VoltoShare_Expose_DE.pdf), [current website brief](docs/WEBSITE_IMPLEMENTATION_BRIEF.md)
- [Brand archive and provenance](design/README.md), [mandatory design skill](.agents/skills/voltoshare-design/SKILL.md)
- [Deployment infrastructure](docs/DEPLOYMENT.md), [website release verification](docs/WEBSITE_RELEASE.md), [app release verification and limitations](docs/APP_RELEASE.md)

## Build and preview

From the repository root:

```sh
python3 scripts/build-website.py
python3 -m http.server 18929 --bind 127.0.0.1 --directory build/website
```

Visit `http://127.0.0.1:18929`. Direct routes have generated directory indexes: `/`, `/geschaeftsmodell/`, `/kontakt/`, `/impressum/`, `/datenschutz/`. Requests without trailing slashes redirect normally. HTML contains the content without JavaScript; JS adds menu, calculator and local enquiry validation. No CMS, database, authentication, analytics or external fonts.

Build writes only into the staging output (default `build/website`, ignored by Git), never directly into the live root. Use `--out /absolute/staging/path` to choose another location. The builder mirrors responsive media layouts as container queries to preserve reflow under content zoom. All original kit files remain unchanged.

## Source organisation and configuration

- `website-src/config.json`: canonical URL, language, project status, app URL/status, enquiry mode/destination, downloads, page metadata.
- `website-src/pages/`: German content fragments. The FAQ and closing enquiry panel were removed on 24 November 2026.
- `website-src/site.css`, `site.mjs`: shared presentation and navigation.
- `website-src/calculator.mjs`, `calculator.css`: pure financial helpers plus accessible UI.
- `website-src/contact.mjs`, `contact.css`: local-only demo enquiry.
- `website-src/finance-model.mjs`, `finance-ui.mjs`, `finance.css`: shared Zurich and Cham scenarios, local browser persistence, live charts.
- `website-src/presentation-data.json`, `presentation.mjs`, `presentation.css`: 17-slide presentation updated from the supplied December PDF, keyboard/fullscreen controls, accessible reading mode and integrated live financial scenarios.
- `website-src/downloads/`: approved baseline PDF and editable PPTX; build/source details in `docs/PRESENTATION_CONTENT.md`.
- `website-src/assets/`: only the public assets needed by this site.
- `sites/website/`: generated deployed files, tracked for review; **do not hand-edit**.
- `sites/app/`: retained original placeholder for rollback; the app service now runs `tenant-app/`.

Only German is implemented; no incomplete English switch. Only `contactMode: "demo"`, `contactDestination: null`, and `appStatus: "placeholder"` or `"demo"` are supported. The build rejects other modes to prevent accidental misrepresentation. Enabling real enquiries requires an explicitly configured receiving operator/backend, server validation and abuse protection, privacy updates, and delivery tests—not merely flipping a setting. No environment secrets or `.env` are needed. The approved draft presentation is downloadable as PDF and editable PowerPoint; only generated public deliverables are exposed, not the original source deck or archive.

The visible app link is **App-Demo**, pointing to the working, explicitly fictional resident demonstration. The landing-page interface is a clearly marked, noninteractive conceptual preview with fictional building/booking information. The app uses a labelled flat sample tariff as a first-version simplification of the proposal’s dynamic tariff plus provider markup.

## Assets and brand sources

Read `design/brand-kit/01_Guidelines/VoltoShare_Design_Guidelines.pdf`, `05_Website/OPENCLAW_IMPLEMENTATION_GUIDE.md`, `design-tokens.json` and `tokens.css`. The newer website brief determines website-only features and German routes.

| Supplied source under `design/brand-kit/` | Website asset |
| --- | --- |
| `02_Logos/voltoshare-logo-navigation.svg` | `website-src/assets/logo-navigation.svg` |
| `02_Logos/voltoshare-logo-white.svg` | `website-src/assets/logo-white.svg` |
| `02_Logos/voltoshare-symbol-green.svg` | `website-src/assets/symbol.svg`, deployed `favicon.svg` |
| `02_Logos/voltoshare-symbol-green.png` | Source for padded apple-touch/192/512 icons |
| `02_Logos/voltoshare-logo-primary.png` | Centred unmodified logo on warm-white `assets/social.png` |
| `03_Images/voltoshare-charger-garage.jpg` | `assets/garage.webp`, 1400 × 781 optimised concept visual |
| `03_Images/icons/*.svg` | `assets/icons/*.svg` |
| `04_Fonts/LiberationSans-Regular.ttf`, `LiberationSans-Bold.ttf` | `assets/fonts/`, self-hosted with original `LICENSE.txt` |
| `05_Website/tokens.css` | `assets/tokens.css`, only font URLs adapted |

No font is missing. Original logo proportions/colours are preserved; no redrawn wordmark or stock imagery. Concept photography is explicitly not a customer installation. Prepared asset files are checked in, so ordinary builds require only Python's standard library. Original images were resized with Pillow, originals preserved. Font licence accompanies the distributed fonts.

## Focused verification

```sh
node --test website-src/calculator.test.mjs
BASE_URL=http://127.0.0.1:18929 node tests/website-browser.mjs
```

Browser checks use the Pi's existing Playwright Core and Chromium. To run elsewhere, provide `PLAYWRIGHT_MODULE=/path/to/playwright-core` and `CHROMIUM_PATH=/path/to/chromium`; no browser dependency is added to the website. `SCREENSHOTS=1` writes temporary review images under `/tmp/volto-*`; inspect and remove them afterward.

## Deploy on the existing Pi

After building and passing checks:

```sh
python3 scripts/deploy-website.py build/website
BASE_URL=https://website-electromobility.mclement.ch node tests/website-browser.mjs
systemctl --user is-active electromobility-website.service electromobility-app.service
```

The deploy script stages and replaces **only** `sites/website`, preserves a dated rollback directory under `~/.local/state/voltoshare/releases/`, and restores the previous root if the replacement rename fails. Existing `scripts/serve.py` reads static files directly; no restart, tunnel, DNS, credentials or app changes are necessary. The replacement is two local directory renames; an in-flight request in that very short interval may need a retry. For rollback, copy the printed backup to a new staging directory and replace `sites/website` with that tree, retaining the failed release outside the public root. The initial blank placeholder backup has no subpages, so restore it directly rather than through the full-release validator.

Public preview remains `noindex, nofollow`. This is not a commercial launch. Operator identity/contact details and commercial terms still need confirmation before real enquiries or operations.

## Financial scenarios and presentation — 24 November 2026

`/finanzen/` offers the supplied Zürich per-apartment case and separate Cham per-wallbox alternative. All source calculator controls are retained; scenario edits stay in this browser and do not affect app invoices. `/praesentation/` and the homepage's final section use one HTML slide player. The resident app links to these project tools under More and in the sidebar.

Mathis’s 28 November revision is the current deck contract: source slides 1–17 with “Case: So wird geladen” removed and Roadmap moved immediately before Q&A. Template branding is replaced with VoltoShare. The numbered Cham finance step follows the original financial case. The website has 17 numbered steps; PDF and editable PowerPoint have 19 pages, because the finance section adds two unnumbered sheets for further assumptions and calculation details. Downloads use deterministic Cham base values from the shared financial model. Ordinary presentation entry starts at Cham base values; an explicit “present scenario” link can carry saved browser assumptions. All native footers follow website numbering. PDF and browser artwork share a native Impress render; stable 2560px PNGs avoid Chromium SVG glyph-paint instability. The private source remains untouched. See `docs/PRESENTATION_CONTENT.md` for the current mapping and authorized edits.

```sh
node --test website-src/calculator.test.mjs website-src/finance-model.test.mjs
python3 scripts/build-website.py
# With staging preview running on port18929:
node scripts/build-presentation-pdf.mjs
python3 scripts/build-website.py
node tests/interactive-presentation-browser.mjs
node tests/website-browser.mjs
```

See `docs/FINANCIAL_MODEL.md` for model corrections and limitations. PPTX text/tables/charts remain editable. The revised deck is rendered through an isolated native Impress runtime for PDF and browser artwork; Microsoft PowerPoint itself is not available on this host. See `docs/PRESENTATION_CONTENT.md` for the source-exact contract and export procedure.

## Presentation viewport update — 27 November 2026

Fullscreen now gives the entire viewport to the slide, preserving its 16:9
aspect ratio without reserving a header or footer. Floating controls appear at
the screen edges (or on Tab/touch) and hide after inactivity. Arrow keys still
navigate, F opens the interactive scenario, and Escape returns/exits. Browsers
without the Fullscreen API use the same viewport-filling layout.

The live finance step is a bounded presentation layout, not an embedded page:
three headline metrics and the cashflow chart lead; four editable levers sit
in a slim supporting rail.
“Weitere Annahmen” and “Rechenweg & Daten” replace the main content pane instead
of extending the slide. On narrow screens only that pane scrolls. Presets,
reset, validation and shared scenario state remain available; the standalone
finance page is unchanged. The native financial slide was also recomposed
with three headline metrics and an open ledger beside the chart, without
changing its source text, figures or chart data.

Focused viewport/interaction regression (native and fallback fullscreen,
1280×720, 1440×900, 1920×1080, 768×1024 and 360×800):

```sh
node tests/presentation-viewport-browser.mjs
```

Set `SCREENSHOTS=1` for temporary `/tmp/volto-viewport-*` review images; inspect
and remove them after checking. Controls in the live view float at the bottom
so they cannot cover the return button or form header.

## Team portraits — 28 November 2026

The two user-supplied portraits are now included on team slide 3: Mathis in the
blue suit and Joel in the white shirt. Editable PowerPoint, native-rendered
PDF and browser artwork use the same portraits. Provenance and originals are
in `design/presentation-assets/team/`; these are not generated headshots.

All five team portraits subsequently received matching light-grey backgrounds
at Mathis's request. The original photos remain as reversible native layers;
the visible background-edited variants, shared edit prompt and provenance are
in `design/presentation-assets/team/`.

## Updated presentation — 1 December 2026

The existing website sequence is preserved (17 numbered steps / 19 export pages),
with updated content from the supplied PDF's VoltoShare section. Zug market data,
Papieri case, product diagrams and copy are refreshed; the existing Roadmap, Cham
scenario and personalized team details remain. No tourism or removed charging-use
slides were added. Rebuild/provenance and the current independent acceptance check
are documented at the top of [PRESENTATION_CONTENT.md](docs/PRESENTATION_CONTENT.md).

## Presentation design refresh — 1 December 2026

Following Mathis's feedback on the initial dark treatment, the presentation is
recomposed around the project's warm-white and forest-green brand system, with
stronger typography and distinct slide layouts. Content and the 17-step / 19-page
structure remain unchanged. See [the brand-led release](docs/PRESENTATION_BRAND_REFRESH_2026-12-01.md)
for the editable-object design pass and independent content-preservation checks.

## Content simplification and Papieri demo — 3 December 2026

The homepage no longer contains the process/resident-journey section, three
platform-role cards, or load-management explanation. The business-model summary
and page now use the selected slide-4 matrix choices and slide-10 payment flows,
with the existing optional calculator retained. The demo property and its
invoice labels are Papieri; existing records are migrated without reseeding.
Slide 10 preserves the exact original payment-flow picture, including its icons,
enlarged within the standard presentation header/footer. Mathis explicitly
preferred exact artwork over the subsequent native reinterpretation.
PDF, PowerPoint, and website artwork share the same render. See
[release verification](docs/CONTENT_SIMPLIFICATION_2026-12-03.md).


## Full-deck alignment review — 3 December 2026

All 16 slides and both finance supplements received a content-preserving alignment
pass: shared text baselines, table/cell padding, bullet indentation, card spacing,
chart captions and footers. Tablet/mobile navigation no longer overlays slide
numbers, and a readable finance alternative is exposed. Matching editable PPTX,
native PDF and browser artwork use revision `344ab685199c`. See the
[review and verification record](docs/PRESENTATION_ALIGNMENT_2026-12-03.md).
