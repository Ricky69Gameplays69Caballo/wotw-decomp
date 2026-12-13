# Whole-game checkpoint 448 — low-level string renderer first draft

Date: 2026-10-24  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Work added

- Added an explicitly **unverified first draft** for `TJ_RenderString__FP20_PSR_FONT_DEFINITIONPUcfffP10_PSR_COLOUR` (412 bytes). It walks the string, maps characters through the font glyph table, draws present glyphs through the original `func_800B42EC` entry, and advances using glyph bounds, the signed font bearing, and the font scale factor. Missing-glyph entries use the fallback advance.
- Added `research/unverified_candidates.ld` as an inventory-only name/address association for the decorated symbol at `0x800B4664`. It is not included in a build or verifier link.
- `func_800B48DC` from checkpoint 447 remains an unverified draft. The new routine is its lower-level string renderer dependency.

## Inventory snapshot

The refreshed `research/FULL_GAME_PROGRESS.json` / `.md` reports 1,632 verified functions out of 2,387, 319,600 verified total-code bytes, 299,184 verified game-specific bytes (38.77% of game code), 100 unverified candidates (24,720 bytes), and 300 assembly fallbacks (415,800 bytes). Verified counts and coverage did not change.

No candidate verifier, compiler, or original-source build was run. Only inventory bookkeeping was refreshed. This draft's floating-point rounding is approximate and earns no verified credit. The full rebuild remains incomplete and nonmatching.

## Next work

Continue recovering missing routines from assembly, marking every new body as a first draft. The nearby glyph-quad helper `func_800B42EC` remains assembly-backed; after that, resume in a different missing subsystem. Do not run candidate verification or builds until requested.
