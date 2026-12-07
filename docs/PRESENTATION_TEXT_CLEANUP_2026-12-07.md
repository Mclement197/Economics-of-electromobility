# Requested slide text removals — 7 December 2026

Apply `scripts/cleanup-presentation-text.py` to the latest verified deck, not
historical design passes. Frozen input and old artwork:
`~/.local/state/voltoshare/text-cleanup-2026-12-07/`.

| Displayed slide | Original source | PDF page | Authorized removal |
| --- | --- | --- | --- |
| 5 | 5 | 5 | “, provisorisch” (retain parentheses and date) |
| 7 | 7 | 7 | Bottom “Abo-Umsatz = …” note |
| 12 | finance | 12 | Live “Szenario, …” note and native equivalent “Papieri-Planungsfall: …” |
| 13 | 15 | 15 | Suffix beginning “ · Rechnerbasis …”; retain source citation |
| 14 | 8 | 16 | Bottom “Generelle Vision: …” note |
| 16 | 17 | 18 | “Teamannahmen — keine statistischen Werte” heading; retain figures below |

Only these native text objects change. Original notes, all other objects,
formatting, calculations and page order remain unchanged. The standalone
finance page retains its scenario note; only presentation mode removes it.

Re-export with `scripts/export-presentation.py`, then build and deploy using
the existing website scripts. The independent `tests/presentation-text-cleanup.py`
gate checks every ZIP payload, permitted text-only changes, manifest revision,
and byte-identical PNGs on all 12 unaffected native pages. Earlier historical
fidelity gates intentionally reject these newly authorized content changes.

## Release verification

Revision `02903ec28b75`: independent package/text/render checks passed;
28 calculator tests and 181 full-deck browser layout checks passed. Reviewed
native renders and sequential browser playback. Public-origin browser check
verified all six affected slides, absence of the live scenario note, and SHA-256
matches for 22 published payloads (manifest, UI module, all 18 PNGs, PDF/PPTX).
Website-only deployment; rollback retained by the standard deploy script.
