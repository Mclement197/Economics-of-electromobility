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
