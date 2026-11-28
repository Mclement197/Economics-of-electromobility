# Source-exact VoltoShare presentation — 27 November 2026 scope revision

Mathis explicitly instructed on 27 November 2026 to **cut the presentation after slide 17** and redesign those first 17 slides. This supersedes the prior requirement to publish all 51 source slides. Within the retained slides, the contract remains **exactly the original content, with cosmetic changes only**. Do not shorten, correct, reinterpret, remove or add their content without a new instruction.

## Authoritative source

Private original: `~/.local/state/voltoshare/source-2026-11-24/Voltoshare_Slides_Final.pptx`.
SHA-256: `1acd77e02c611e7e8bff836a790a47de6334cbbf0c526c7fe9f057bcf0bb7202`.

- Only **original slides 1–17**, in source order, are published in the editable PowerPoint, PDF and browser. Original slides 18–51 (FlexRide/tourism) are excluded from those artifacts, navigation and public artwork directories. The complete 51-slide private source remains untouched.
- The retained source's hidden flags (8, 13) remain in editable PowerPoint. The browser and PDF include these pages so all content can be inspected.
- Original wording, capitalization, typos, team details, student identifiers, placeholders, financial labels, source references, images, native chart data and notes are retained. No editorial corrections are applied—even where the old slides are inconsistent with the project brief.
- Charging chart includes all **three** source series, including the constant 45 kW limit. Original financial charts and their data are retained.
- The extra Cham slide and editorial discussion prompts from the previous output are removed. The separately supplied calculator remains available as a **separate interactive tool**, not inserted into the original deck.

## One visual source

`scripts/build-presentation.py` selects the first 17 original slides and styles their editable objects without replacing their content. Dropped slide relationships are removed before saving. The `presentation_premium_intro.py` and `presentation_premium_story.py` passes apply the current design after the baseline styling. The brand starter remains a visual reference; preserving the original object content takes precedence over importing those objects into a new starter.

`scripts/export-presentation.py` renders the redesigned PPTX through native LibreOffice Impress with `ExportHiddenSlides=true`, producing:

1. The downloadable, selectable-text 17-page PDF.
2. A vector SVG render per page in `website-src/assets/slides/` for the browser player.
3. `presentation-data.json`: exact source text, notes, chart tables and page metadata for the accessible reading mode.

The same render powers PDF and website; the editable PPTX retains original pictures, native text and charts. Browser SVGs are display artifacts, not the PowerPoint source. Fonts and the supplied brand files remain unchanged. A content hash versions artwork URLs. The manifest records `includedSourceSlides: [1, …, 17]`. Export and staging builds remove obsolete slide SVGs; deployment rejects a manifest or artwork directory that still includes the appendix.

## Interaction boundaries

- Keyboard navigation, slide overview and fullscreen operate on all 17 pages.
- Reading mode exposes the original text and chart data at readable phone sizes. The artwork itself remains fixed 16:9 to preserve the composition.
- The **Live-Szenario** is an integrated browser presentation step after original slide 14 (also available from the toolbar), using the existing financial model and browser-local saved assumptions. It does not overwrite source slide values, PDF or PPTX. The financial page and tenant application data are unchanged.
- Original notes remain separate from reading text. No editorial qualifications are inserted into the slide content.

## Build

```sh
# python-pptx and Pillow authoring environment; native Impress + pdftocairo required
python scripts/build-presentation.py
python scripts/export-presentation.py --office /path/to/libreoffice
python tests/presentation-fidelity.py
python3 scripts/build-website.py
BASE_URL=http://127.0.0.1:18929 node tests/interactive-presentation-browser.mjs
```

An isolated local Impress runtime may be used via `LIBREOFFICE`; the export wrapper `scripts/build-presentation-pdf.mjs` accepts `PRESENTATION_PYTHON` and forwards arguments to the Python exporter. There is no browser-CDN or office-runtime dependency in the deployed static site.

The original source is kept private; only the requested redesigned presentation and its display assets are published. The brand archive and unrelated application state are not published or changed.

## Finance visual revision — 27 November 2026, follow-up

After Mat rejected the finance layout, slide 14 was recomposed again: three
headline metrics above an open ledger and native cashflow chart. The final
cost row has a separate source-note margin. No original words, values, chart
series, notes or hidden flags changed. The other 16 slide artworks remain
byte-identical to the preceding release.

The separate interactive step now follows a presentation hierarchy: financial
results first, a broad chart, then four controls in a supporting horizontal
rail. Model/reset and detailed assumptions are secondary controls at the
bottom. All calculations still use the shared finance model; the standalone
finance page remains unchanged. Avoid reverting this to a dashboard sidebar
or putting multiple toolbars above the financial takeaway.

The missing team portraits are not resolved by this finance release. The
correct image files for Mathis and Joel are still required; do not invent or
substitute portraits based only on matching names.

## Supplied team portraits — 28 November 2026

Mathis provided the two actual profile-photo JPEGs and explicitly identified
himself as the person in the blue suit. The white-shirt photo is Joel's.
They replace the two decorative avatars on slide 3; original source wording,
other portraits, notes and all other slides are retained. The original JPEG
bytes are stored in `design/presentation-assets/team/` and embedded in native,
editable circular picture frames. No generated or inferred substitute images
are used. This resolves the missing-portrait limitation noted above.

The fidelity test additionally binds each supplied image's SHA-256 to the
correct person, slide, frame position, circle geometry and descriptive text.

## Grey portrait backgrounds — 28 November 2026

Mathis subsequently requested grey backgrounds for all five team portraits.
Background-only variants were made with the built-in image-editing tool and
visually compared with their originals. The shared prompt and hashes are in
`design/presentation-assets/team/grey-backgrounds.json`; assets are the five
`*-grey.png` files beside the unchanged originals.

On slide 3 the visible variants use the original circular frame positions and
crop fractions. Original picture objects stay beneath the variants, preserving
a non-destructive original inside the editable PowerPoint. The test checks both
the retained originals and all five topmost grey variants. Only team slide 3
changes; other slides, notes, text and financial charts remain untouched.

## Photo caption cleanup — 28 November 2026

At Mathis's explicit request, the four standalone “Bild” placeholder captions
below the portraits on slide 3 are removed from the editable deck, PDF, browser
artwork and reading transcript. This is a narrowly authorized text exception:
all names, student numbers, other wording, images, notes and slides are retained.
Build/export and the independent fidelity checker enforce the exact four-label
removal against the untouched original source.
