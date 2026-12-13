# Whole-game checkpoint 449 — interface glyph quad first draft

Date: 2026-10-24  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Work added

- Added an explicitly **unverified first draft** for `func_800B42EC` (512 bytes) in `research/unverified_candidates.cpp`. The routine resolves image-format metadata, computes normalized UV coordinates, applies the game's byte-color expansion when a tint is supplied, and queues the quad through `func_800B40C4`.
- Added `func_800B42EC = 0x800B42EC` to `research/unverified_candidates.ld` as an inventory-only symbol/address association. The file is not included in a build or verifier link.
- The adjacent `func_800B4800` width-measure routine was found to already have a separately verified candidate, so no duplicate draft was retained.

## Inventory snapshot

The refreshed `research/FULL_GAME_PROGRESS.json` / `.md` reports 1,632 verified functions out of 2,387, 319,600 verified total-code bytes, 299,184 verified game-specific bytes (38.77% of game code), 101 unverified candidates (25,232 bytes), and 299 assembly fallbacks (415,288 bytes). Verified coverage did not change.

No candidate verifier, compiler, or original-source build was run. Only inventory bookkeeping was refreshed. `func_800B42EC`'s metadata interpretation and PPC float rounding remain first-draft assumptions; this does not earn verified credit. The full rebuild remains incomplete and nonmatching.

## Next work

Continue recovering remaining assembly fallbacks as explicitly unverified first drafts. The text-render path now has first drafts for the formatted-text wrapper, string renderer, and glyph quad helper. Move next to an unrepresented missing subsystem, preserving unknown field names and avoiding verification/build steps until requested.
