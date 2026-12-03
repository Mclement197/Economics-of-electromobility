# Website simplification, slide 10 and Papieri — 3 December 2026

## Authorized changes

- Removed homepage process/resident journey, the three platform-role cards and
  load-management callout, plus the now-obsolete hero anchor link.
- Simplified the homepage business-model summary and dedicated page from slide
  4's selected matrix choices (Buy, @ home, instant, Charging Point, Pay per use
  plus monthly subscription, Privately owned) and slide 10's payment flows.
  Explanatory copy drops from 453 to 161 words, excluding the unchanged optional
  calculator. The brief unresolved vacancy question remains.
- Displayed slide 10 / PDF page 10 / original template slide 11 now contains only
  the supplied revenue image, enlarged from 5.91 to 12.03 inches wide, centered
  without cropping on warm white. Surrounding title, notes, footer and logo are
  removed from the artwork. The image's own text/pixels remain unchanged; its
  original accessibility transcript is retained in speaker notes. The browser
  navigation label and slide count are unchanged.
- Demo property renamed from Lindenhof to Papieri, including existing invoice
  display snapshots and future seeds, without resetting any accounts or data.
  The homepage's static app preview uses the same new name.

## Verification

- 320 independent PowerPoint/PDF/manifest fidelity checks passed, with only the
  explicit page-10 content-removal exception. The other 18 native slide XMLs and
  their rendered PNGs are byte-identical to the preceding release.
- New slide 10 native render visually inspected; original diagram aspect ratio
  retained and surrounding visible copy absent.
- 129 website browser checks passed, including 320/360/768/1440px reflow,
  navigation, internal links, calculator behavior and 200% zoom.
- App's 34 tests passed; targeted migration checks preserve every other field.
  A live database backup preceded the migration. One property name and three
  invoice labels changed; all other core/user data matched the pre-migration
  snapshot. No static changes or collectstatic were needed; service restarted.

Final integration and public-delivery results are recorded below.

## Delivery

- 223 presentation/finance browser integration checks passed.
- Homepage and business-model pages visually reviewed at 1440px and 360px.
  Removed an obsolete calculator spacing override found during review.
- Public website browser smoke passed: requested sections/anchor absent, Papieri
  preview, simplified business model, no overflow at 360/768/1440px, calculator
  spacing restored, and current slide-10 artwork rendered and visually checked.
- Public authenticated demo browser verified Papieri on all five app routes and
  all three printable invoices. API and origin/public health checks pass.
- Public manifest, PDF and PPTX match local verified bytes exactly.
  Revision: `f1addcd43853`.
  PDF SHA-256: `dc31211950f17487b4da7f8418c9918693fadb74ebc16c2a8acaa72a7868dd55`.
  PPTX SHA-256: `f1addcd438531ac8e2d81b9c8e46e9f2891e7996cca26b86dbe4ea76d98902ad`.
- Website rollback: `~/.local/state/voltoshare/releases/website-20261203T200942073941Z`.
  App DB backup: `~/.local/state/voltoshare/backups/voltoshare-20261203T200619097656Z.sqlite3`.
  App's rename migration is reversible. No DNS/tunnel changes.

## Follow-up: native slide 10 with standard header/footer

Mathis clarified that the standard slide chrome should remain and requested a
native design rather than a single picture. This supersedes the image-only
composition documented above. The original title/subtitle, footer rule, logo,
label and page number are restored. `presentation_revenue_diagram.py` builds
editable text boxes, four payment/value arrows and the forest-green operator
panel with the supplied white logo. The original revenue image remains in the
source assets but is not embedded on the revised slide.

Verification: 325 independent fidelity checks passed, including exact diagram
labels, selectable PDF text, accessible reading content, preserved notes and
header/footer geometry matching slide 9. All 18 other native page XMLs and PNG
renders are byte-identical to the preceding release. Parent and independent
reviewer inspected the native render: no clipping, overlap or arrow-direction
errors. Staging browser checks passed at 360/768/1440px. No website copy, app or
financial calculation changes in this follow-up.

Revision: `3786e2accbef`. Website rollback:
`~/.local/state/voltoshare/releases/website-20261203T202311126141Z`.

Public delivery verified after a transient origin timeout/HTTP502 cleared without
service or tunnel changes. Public browser rendered the current slide10, verified
its reading-mode labels and 360/768/1440px layouts. Public manifest/PDF/PPTX all
match the verified release byte-for-byte. PDF SHA-256:
`2f0cfbce2a1bc12a51fcf37a833566ab77978d91d854f35d23232d4ea56d348f`;
PPTX SHA-256: `3786e2accbef5c74ac4c179ad5ceb4fdfd76360b4146f8b2d5e372558be4b8bb`.

## Latest correction: original diagram design exactly preserved

Mathis rejected the native redesign: the diagram must look exactly like the
original supplied picture, including every icon. The current build therefore
uses that original JPEG unchanged, not a reconstructed approximation. It is
uncropped, unrotated and unstretched, at x0.65/y2.05/w12.03 inches with its original
aspect ratio. Standard header/subtitle/footer/logo/page10 remain; surrounding
body copy stays removed. This supersedes the native diagram release above.
The native experiment is archived, no longer called. The diagram itself is a
picture object, not individually editable shapes; header/footer remain editable.
Original notes remain available, with no changes to other slides or app/site copy.

The final exact-artwork correction passed 329 fidelity checks, including original
picture bytes, crop/geometry/appearance, header/footer geometry and preserved
notes. Native render and public browser rendering were visually inspected.
All18 other page renders are unchanged. Staging/public browser checks passed at
360/768/1440px, including header/footer and original accessibility notes.
Public manifest/PDF/PPTX match local bytes. Revision `f2870efe82e0`.
PDF SHA-256: `0aa4376c157728ed2ef374bc80d1a71edfc0f394d1555dbed61427c634954897`.
PPTX SHA-256: `f2870efe82e0d2f5c2ec44099c095d88618734229cba29b1c5bc3836e094e84a`.
Rollback: `~/.local/state/voltoshare/releases/website-20261203T203317033735Z`.
