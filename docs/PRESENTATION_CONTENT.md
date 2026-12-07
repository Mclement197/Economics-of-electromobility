# Slide text cleanup — 7 December 2026

The latest [six requested removals](PRESENTATION_TEXT_CLEANUP_2026-12-07.md)
supersede the notes on slides 5, 7, 12, 13, 14 and 16 below.
Preserve this latest deck for subsequent edits.

# Roadmap Phase 2 alignment — 7 December 2026

The [Roadmap follow-up](PRESENTATION_ROADMAP_TAGLINE_2026-12-07.md) aligns the
Phase 2 label and caption and adds “private” to the Airbnb tagline. Only two
Roadmap text objects change. A subsequent one-word correction replaces
“funktionieren” with “funktioniert” in the Pilot description (shape55).
Current revision: `76cb511ec283`.

# Market slides 5–7 — 7 December 2026

The [market update](PRESENTATION_MARKET_2026-12-07.md) replaces only slides 5–7
with the exact content from the latest supplied PDF, in the existing design.
Market revision: `785910e4d9da`. Later Papieri figures and all other slides
remain unchanged; the new CHF25 market assumption is not a calculator change.

# Slide 11 house illustration — 6 December 2026

The [house-layout follow-up](PRESENTATION_HOUSE_2026-12-06.md) adds a native,
editable apartment building and six charging points, inspired by Mathis's image.
Only the slide 11 assumption rows move; all current figures, notes and other
pages remain unchanged. Historical revision: `2c52650966f8` (including the cover QR follow-up).

# Current Zug/Papieri revision — 3 December 2026

The active deck now has **16 numbered slides / 18 export pages**, with one
consistent Papieri case. Former slide12 was removed; finance is now slide12.
Slides4 and8–10 await the referenced updated PowerPoint/Robin material.
See [revision and verification](PAPIERI_REVISION_2026-12-03.md). This supersedes the historical counts and
financial assumptions below.

# Exact original diagram — latest 3 December 2026 correction

Mathis rejected the native reinterpretation and explicitly requires the design
to be exactly the original picture, including all icons. Preserve the supplied
`revenue-model.jpg` unchanged (not a recreated approximation), enlarged without
cropping or stretching to 12.03 inches wide at x0.65/y2.05. Keep the standard
header, subtitle, footer label/logo/rule and page number. Surrounding body-copy
blocks remain removed. This supersedes the native reconstruction below; its
experimental module is archived and not called by the build. Exact visual
fidelity takes priority over the earlier suggestion to reconstruct the diagram.
The PowerPoint keeps editable header/footer objects and the original picture as
a picture object; the diagram is not claimed as individually editable shapes.
Original diagram notes/transcript and all other slides remain unchanged.

# Native diagram with standard chrome — 3 December 2026 follow-up

Mathis clarified that slide 10 should keep the standard header/footer and that
the diagram should be designed into the slide rather than displayed as a single
picture. This supersedes the image-only exception below. Original template slide
11 remains displayed slide 10 / PDF page 10. Restore its original title, subtitle,
footer label, logo, rule and number. Replace the dark revenue JPEG with editable
native text boxes, four directional arrows and a forest-green operator panel
using the supplied white logo. Diagram labels follow the supplied image/notes;
previously removed surrounding benefit paragraphs stay removed. The original
image stays untouched in the design assets and source files. Notes remain exact.

The generator is `scripts/presentation_revenue_diagram.py`, called by the final
brand pass. The independent fidelity gate checks the exact authorized diagram
labels and header/footer, and preserves all other pages against the frozen source.

# Image-only slide 10 — 3 December 2026

Mathis explicitly authorized removing **all text around the revenue infographic**
and making the image larger on a light canvas. Mapping: original template slide
**11**, displayed website slide **10**, physical PDF/PowerPoint page **10**.
The source image and its notes/alt transcript remain unchanged. The slide has no
visible title, surrounding copy, logo or footer number; navigation still counts
it as slide 10. All other pages retain their existing content/order. The final
brand pass applies this scoped exception; the independent design-fidelity check
allows only these removals, not changes to any other slide.

# Current design — 1 December 2026

The approved December content below is unchanged. Mathis rejected the earlier
dark-first treatment as too superficial and requested a fresh, brand-led
recomposition. The current direction follows VoltoShare's warm-white/forest-green
kit, bold typography and distinct editorial layouts. See
[brand-led design release](PRESENTATION_BRAND_REFRESH_2026-12-01.md).
Use `tests/presentation-design-fidelity.py` for the design-only acceptance gate;
it compares against the frozen approved December content deck.

# Current presentation content — 1 December 2026

The supplied **Voltoshare Slides Final.pdf** updates the content of the existing
website presentation; Mathis explicitly clarified that this is not a replacement
of its slide selection or sequence. Keep **17 numbered website steps / 19 native
PDF and PowerPoint pages**, including the existing visible Roadmap before Q&A,
the interactive Cham step and its two unnumbered export supplements. Do not add
the unrelated FlexRide/tourism pages or the previously removed charging-use slide.

Private received PDF: `~/.local/state/voltoshare/source-2026-12-01/Voltoshare_Slides_Final.pdf`.
SHA-256: `ff1ccde84dde4e8cab98332db0d6fbe3edd674bac8a8abc86e6cb460fc5b924d`.
PDF pages 1–15 update template source slides 1–7, 9–12, 14–17. The PDF has no
recoverable PowerPoint hidden-slide flags. Existing visible Roadmap content is
retained (its `sourcePdfPage` is null), not reconstructed from an absent page.
The private original PPTX remains the editable layout/template source.

Changes include Zug market figures, Papieri (270 apartments / 6 shared charging
points), the updated garage scheme, platform descriptions/images, business-model
matrix and revenue infographic. Prior personalized portraits, grey backgrounds,
removed Bild captions and Mathis's supplied student number remain. Other updated
student numbers are taken from the new PDF. The source's financial example still
uses 60 apartments / 15 chargers and the appendix still cites Zürich: these are
preserved as supplied, not silently reconciled or researched anew. The existing
interactive Cham model remains a separate scenario with unchanged baseline values.

`scripts/presentation-content-2026-12-01.json` records literal text replacements;
`presentation_december_content.py` and `presentation_december_visuals.py` apply the
new content after the existing design passes. The received diagram/photo JPEGs
and provenance are in `design/presentation-assets/december-2026/`. Text, tables,
financial charts, garage bays and business-model choices remain editable; the
supplied revenue infographic remains an image with an accessible notes transcript.
The same native render supplies downloadable PDF and website artwork.

Rebuild and verify (python-pptx + Pillow, native LibreOffice **Impress**, Poppler):

```sh
/tmp/volto-redesign-venv/bin/python scripts/build-presentation.py
/tmp/volto-redesign-venv/bin/python scripts/export-presentation.py --office /tmp/volto-lo/root/usr/lib/libreoffice/program/soffice
python3 tests/presentation-december-fidelity.py
python3 scripts/build-website.py
# Preview build/website on 127.0.0.1:18929, then:
node tests/interactive-presentation-browser.mjs
node tests/presentation-reliability-browser.mjs
```

The above temporary authoring environments already exist on this host; if they
are unavailable, use equivalent installed dependencies. System LibreOffice has
Writer but not Impress and cannot load PPTX. Do not mistake its zero exit status
for a successful conversion; the exporter requires a fresh PDF.
The historical `tests/presentation-fidelity.py` targets the November source-only
contract and is superseded by `tests/presentation-december-fidelity.py` for this
content update; its unchanged Office and portrait helpers are reused.

## Verification of the December update

- 335 independent content/native/PDF/transcript fidelity checks passed.
- 223 presentation/finance browser checks passed, including exact PDF/PPTX bytes.
- 932 fullscreen reliability checks passed at 1280, 1366 and 1920 widths in
  native and fallback fullscreen; mobile reading mode verified at 360/768.
- 26 financial/calculator unit tests passed; the financial model is unchanged.
- All 19 native pages visually reviewed; updated agenda and Papieri labels fixed
  and re-rendered before release. Public manifest and both downloads matched the
  final local release byte-for-byte (presentation revision `db1f180863d8`).
- Existing website-only deployment preserved a rollback copy; app and hosting
  configuration are unchanged.

---

## Student number — 30 November 2026

Mathis explicitly supplied **24-625-303** for his Legi-Nr. on team slide 3.
Replace only his original shape 39 placeholder; all other team details remain
unchanged. The build and independent source-fidelity check allow this exact edit.

# Current presentation scope — 28 November 2026

This section supersedes the historical 27 November exact-order and browser-only
finance rules recorded below. Mathis explicitly requested these editorial changes:

- Remove the named **Case: So wird geladen** slide (original 13; called 12 in
  the request), retaining original 12, the building assumptions.
- Move original 8, Roadmap, immediately before original 16, Q&A. Unhide it so
  it actually plays in that position in editable PowerPoint too.
- Replace template FlexRide branding with VoltoShare throughout the exported
  Office package, native artwork and accessible text. The private source and
  received brand kit are not modified.
- Add the Cham financial scenario as numbered website/native slide 13 after
  the original financial case. Export two additional unnumbered finance sheets
  directly after it, for further assumptions and calculation details.
- Remove acquisition controls/content and the public-AC comparison from the
  visible finance interface and exports; preserve underlying historical model
  functions. Hidden acquisition settings are forced off in the public UI.
- Default ordinary finance/presentation entry to Cham. Explicit scenario links
  may carry saved values; downloads are clearly labelled Cham base assumptions.
- Reposition agenda entries and renumber native footers to match the website.

The retained source order is **1, 2, 3, 4, 5, 6, 7, 9, 10, 11, 12, 14, 15, 8,
16, 17**. `scripts/presentation_structure.py` records the mapping. There are
**17 numbered website steps and 19 PDF/PowerPoint pages**. Native PDF pages
14 and 15 have no page-number shape; subsequent native footers continue with
website slide 14. Number labels are ordinary editable text, not automatic
`slidenum` fields: native renderers would otherwise count the extra physical
pages despite a different cached number. Source notes, charts, data and pictures otherwise remain
faithful, including the previously authorized portraits and Bild-label removal.

The finance slides are editable native text, tables and charts, generated from
`calculateFinance({preset:'cham'})`, visible assumption groups and annual rows
in `website-src/finance-model.mjs`. They are not screenshots of a long page or
an iframe. Browser interaction continues to use that same model.

The exporter extracts accessible content from the revised native PPTX and maps
browser images to the corresponding PDF pages. `supplementPages` records the
two unnumbered print sheets; the browser print view includes all 19 pages.
Independent fidelity tests transform only the authorized source exceptions,
then compare all retained source text, media, native chart data and notes.

## Shared alignment grid — 28 November 2026

The final `scripts/presentation_grid.py` pass runs after every per-slide design
pass. Content titles use x=0.65in/y=0.55in, 35pt bold, and a 12.03in-wide box;
subtitles use the same left margin at y=1.43in, 14pt. Cover and Q&A keep their
display compositions, but share the footer grid. All 17 numbered slides now
have a regular 10pt right-aligned number in the exact same box:
x=12.13in/y=7.05in/w=0.55in/h=0.20in. This includes cover1 and Q&A16; the two
supplementary finance pages remain unnumbered. Footer text, rule and logo share
one baseline and geometry, applied last so individual designs cannot override
alignment. The interactive finance canvas mirrors these native coordinates.
Independent checks cover both Office geometry/style and actual PDF number
bounds; an equal text-box position alone is insufficient when paragraph
alignment or font metrics differ.

## Browser presenting controls — 28 November 2026

The ordinary and fullscreen players share one centered 16:9 `.deck-canvas`.
Static images and the interactive financial slide occupy the same rectangle;
the finance composition is a 1600×900 logical canvas scaled as one unit. The
base scenario fits without scrolling, while advanced assumptions and detailed
calculations scroll only inside their panel. The logical canvas uses CSS zoom rather than a compositor transform: transformed
scroll panes painted over the title despite correct DOM geometry. Whole-viewport
screenshots and cropped title-pixel comparisons guard that rendering path.
Compact groups use named sections; standalone finance retains fieldset/legend
semantics. Native downloads are unchanged.

- Two persistent, icon-only arrows sit at the fullscreen viewport’s bottom-right,
  with 14px glyphs and 44px pointer targets. On narrow ordinary pages they sit
  just below the canvas so they cannot overlap scaled finance controls. They do not reserve a navigation footer.
- Right/Down/PageDown/Space advance; Left/Up/PageUp/Shift+Space go back;
  Home/End select the first/last slide. Held keys do not skip multiple slides.
- Fullscreen keyboard navigation listens at the document boundary, so lost
  canvas focus cannot disable it. Input/select/slider editing keeps native keys;
  Space on a focused button activates that button exactly once.
- Escape exits fullscreen immediately without changing slides. In normal page
  mode Escape can close the overview or return from finance to the prior slide.
- The optional toolbar appears at the top edge or on Tab. Native browser
  fullscreen and the fixed-viewport fallback use the same layout and controls.
- All 17 images are prefetched. Each static slide keeps an immutable artwork
  node, decoded off-DOM before display. Image replacement, finance visibility
  and the counter commit together; the current slide stays visible while a
  destination is loading. A render-version guard discards superseded loads, so
  rapid next/back input cannot flash a stale slide. Failed preloads retry once.
  `tests/presentation-transition-browser.mjs` holds the next image request and
  samples animation frames across normal, native and fallback presentation.

Regression coverage: `tests/presentation-reliability-browser.mjs` rehearses the
full deck forwards and backwards in native and fallback fullscreen, including
focus loss, keyboard/button controls, preserved finance edits and equal frame
geometry at 1280×720, 1366×768 and 1920×1080. The existing viewport suite also
covers portrait/mobile layouts and the ordinary standalone finance page.

### Verification of alignment and transition release

The regenerated native artifacts passed 771 fidelity/layout checks. The final
browser build passed 218 integration checks, 312 fullscreen reliability checks
(native and fallback at 1280×720), and 87 delayed-image transition checks in all
three display modes. The transition regression fails the captured old module.
Public checks exercised all nine transition cases: eight passed in the first
run, then the final case passed independently after a page-load network timeout.
Both public downloads matched the reviewed local files byte-for-byte. Earlier
intermittent public asset failures correlated with tunnel QUIC transport timeouts;
origin remained healthy. No tunnel/service configuration was changed for this
release. This is not a guarantee of network availability; decoded/preloaded
artwork and retaining the current frame avoid showing a wrong slide while loading.

---

## Historical decisions (superseded where stated above)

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
