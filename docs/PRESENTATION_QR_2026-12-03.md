# Q&A website QR — 3 December 2026

Mathis requested a QR code linking directly to
`https://website-electromobility.mclement.ch/` on Q&A.

- Mapping: source slide 16 → displayed slide 15 → physical PDF/PPTX page 17.
- Frozen prior deck: `~/.local/state/voltoshare/qa-qr-baseline-2026-12-03/VoltoShare-Praesentation.pptx`.
- Baseline SHA-256: `344ab685199c0116604c2c825f12d7562a6d7404f9a07445f808dc7075304236`.
- New revision: `39de306dbd29`.
- One native picture added below Q&A, with black modules, a white quiet zone,
  and the destination in its alt description. No tracking or redirect provider.
- All existing objects, text, images, notes and links remain unchanged.

The current release patches the frozen final deck directly; it does not replay
historical design passes. `scripts/presentation_qa_qr.py` is also invoked after
alignment by the full builder so subsequent rebuilds retain this addition.
QR generation/provenance is in `design/presentation-assets/qr/README.md`.

The existing fidelity gate allows only this exact QR asset on this exact page,
and still checks every original text, picture, table, chart, note and link.
Native rendering uses LibreOffice Impress, not Microsoft PowerPoint.

## Verification

- All 17 unaffected slides retain exact native slide XML; every original Q&A
  object is unchanged. Slide relationship payloads are preserved, with only the
  additional QR image relationship (ZIP part names may renumber on save).
- All 17 unaffected PNG renders are byte-identical to the prior release.
- 230 content/geometry/revision/transcript assertions and Papieri checks pass.
- 148 staging browser assertions pass, including exact PDF/PPTX download bytes.
- The same 148 assertions pass on public HTTPS, with matching downloads; QR
  also decodes from a fresh public-site fullscreen browser screenshot.
- QR decodes to the exact requested URL from the final native PDF-derived page
  and from the actual 1280×720 fullscreen browser screenshot.
- Final native page and browser screenshot visually reviewed: clear separation
  from the Q descender, left alignment, intact quiet zone, no obscured content.
- Only the website deployed; website and tenant-app services remain active.
- Rollback: `~/.local/state/voltoshare/releases/website-20261203T215255693594Z`.
