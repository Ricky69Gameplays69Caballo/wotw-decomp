# Whole-game checkpoint 477 — formatted text path

Date: 2026-10-24  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Work added

- Added an explicitly unverified structural first draft for `TJ_RenderFormattedString__FP24_PSR_FORMATTED_TEXT_DATAffPce` at `0x8000B91C` (848 bytes). The notes describe formatted-buffer expansion, newline counting, iterator-driven line rendering, flag-selected alignment/spacing adjustments, and calls into the glyph renderer.
- Added an explicitly unverified structural first draft for `func_8000BC6C` at `0x8000BC6C` (524 bytes), describing font-context width measurement, glyph lookup/advance, and special inline control cases.
- Added an explicitly unverified structural first draft for `func_8000BE78` at `0x8000BE78` (600 bytes), describing formatted-string iteration and maximum text extent measurement.
- Confirmed `APP_GetBytesFromMemory__FPvi` at `0x8000C0D0` already has recovered source in the engine I/O candidate module; it was not counted as new work.
- Registered both entries in the candidate address map. The source entries are documentation markers/placeholders, not executable translations.
- Refreshed inventory bookkeeping only. No verifier, compiler, original-source build, or runtime was run.

## Inventory snapshot

2,437 functions; 1,631 verified functions; 318,616 verified total-code bytes (33.02%); 298,200 verified game-specific bytes (38.64%); 180 unverified candidates (74,692 bytes); 271 assembly fallbacks (366,812 bytes).

## Next work

Continue with `APP_Render__Fv` (`0x8000D2B4`, 1,172 bytes), the next non-padding assembly fallback. Preserve the no-verification constraint.
