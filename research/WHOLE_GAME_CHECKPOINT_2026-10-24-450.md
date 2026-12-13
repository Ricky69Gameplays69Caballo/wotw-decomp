# Whole-game checkpoint 450 — renderer resource preparation first draft

Date: 2026-10-24  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Work added

- Added an explicitly **unverified first draft** for `func_800AE7A8` (412 bytes) in `research/unverified_candidates.cpp`. The draft traverses sentinel-terminated component records, derives a source stride, remaps packed indices, clears matching six-byte output records, flushes the affected source and destination ranges, and clears `0xFF` entries in the remap table.
- Added `func_800AE7A8 = 0x800AE7A8` to `research/unverified_candidates.ld` as an inventory-only symbol/address association. The file is not included in a build or verifier link.
- The first-draft glyph quad helper `func_800B42EC` from checkpoint 449 remains unverified.

## Inventory snapshot

The refreshed `research/FULL_GAME_PROGRESS.json` / `.md` reports 1,632 verified functions out of 2,387, 319,600 verified total-code bytes, 299,184 verified game-specific bytes (38.77% of game code), 102 unverified candidates (25,644 bytes), and 298 assembly fallbacks (414,876 bytes). Verified coverage did not change.

No candidate verifier, compiler, or original-source build was run. Only inventory bookkeeping was refreshed. `func_800AE7A8`'s resource-field meanings and packed-record interpretation are provisional; it earns no verified credit. The full rebuild remains incomplete and nonmatching.

## Next work

Continue converting remaining assembly fallbacks into clearly labeled first drafts. Continue toward gameplay, terrain, and arena-event routines as well as rendering, while preserving uncertain field meanings. Do not run candidate verification or builds until requested.
