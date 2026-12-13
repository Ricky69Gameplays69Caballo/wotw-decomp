# Whole-game checkpoint 460 — Ship arena initializer first draft

Date: 2026-10-24  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Work added

- Added an explicitly **unverified first draft** for `LoadAndInitialiseData__7CShipSE` at `0x80073FEC` (1,048 bytes), in the `world_objects_arenas` subsystem.
- The draft models the three numbered character-set loads and per-slot animation defaults; 96 sparse float writes from the Ship arena's static parameter table; BAD loading; three geometry lookups; and three trailing zeroed halfwords.
- The float-table fields and arena layout names remain unknown. Calls use original DOL helper addresses. The draft has not been compiled or compared against the DOL.
- Added the candidate symbol/address association in `research/unverified_candidates.ld`.

## Inventory snapshot

The refreshed inventory reports 2,388 total functions, 1,632 verified functions, 319,600 verified total-code bytes, and 299,184 verified game-specific bytes (38.77%). There are 112 unverified candidates (33,372 bytes) and 289 assembly fallbacks (407,148 bytes). Verified coverage did not change.

No candidate verifier, compiler, original-source build, or runtime was run. Only inventory bookkeeping was refreshed. The candidate remains unverified and does not claim matching decompilation.

## Next work

Continue reconstructing missing game-specific arena, gameplay, collision, and renderer routines as clearly marked drafts. Preserve the no-verification constraint unless the user changes it.
