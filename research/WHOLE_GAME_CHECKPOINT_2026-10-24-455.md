# Whole-game checkpoint 455 — renderer matrix helper first draft

Date: 2026-10-24  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Work added

- Added an explicitly **unverified first draft** for `func_800B8950` at `0x800B8950` (412 bytes) in `research/unverified_candidates.cpp`.
- It copies a 0x40-byte matrix block into one renderer global, copies that into a second block while negating four float fields, submits the result through the original renderer routine, and conditionally invokes additional renderer setup based on the second argument.
- Renderer global meanings and callee contracts are inferred from the assembly; helper internals remain original-DOL calls.
- Added the inventory-only symbol/address association to `research/unverified_candidates.ld`.

## Inventory snapshot

The refreshed inventory reports 2,388 functions, 1,632 verified functions, 319,600 verified total-code bytes, 299,184 verified game-specific bytes (38.77%), 107 unverified candidates (30,360 bytes), and 294 assembly fallbacks (410,160 bytes). Verified coverage did not change.

No candidate verifier, compiler, or original-source build was run. Only inventory bookkeeping was refreshed. The routine is not established as correct or matching.

## Next work

Continue drafting remaining assembly fallbacks across gameplay, arena and renderer subsystems. Keep drafts explicitly unverified and do not run candidate verification or builds unless requested.
