# Website QR

Requested by Mathis on 3 December 2026 for Q&A (displayed slide 15 / PDF page 17).
Payload: `https://website-electromobility.mclement.ch/` (direct, no redirect service).

`website.png` is generated with Python qrcode 8.2, error correction Q,
20 pixels/module, four-module white quiet zone, black modules on white.
No image generation or logo overlay. The native picture has a URL alt description.
The saved PNG is the build input; ordinary deck rebuilds need no QR dependency.

Placement: x0.65 / y4.5 / 2.1 × 2.1 inches, below Q&A on its green panel.
Existing slide objects are unchanged. `scripts/presentation_qa_qr.py` applies
this one addition after the alignment pass in future full builds.
