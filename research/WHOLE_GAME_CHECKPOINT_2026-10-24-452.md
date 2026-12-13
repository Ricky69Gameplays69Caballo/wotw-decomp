# Whole-game checkpoint 452 — cabin geometry offset first draft

Date: 2026-10-24  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Work added

- Added an explicitly **unverified first draft** for `func_8006A8AC` at `0x8006A8AC` in `research/unverified_candidates.cpp`. The draft handles the five conditional geometry offsets, the special `0x2900` path, mesh iteration, and clearing the consumed offset slots.
- Added the inventory-only symbol/address association in `research/unverified_candidates.ld`.
- The implementation calls original DOL geometry lookup/iteration entries at `0x800B1B00` and `0x800B1EC4`. Vertex layout interpretation and the meaning of the hit-mode flag still need verification.
- Important span caveat: the inventory currently assigns 1,764 bytes to `func_8006A8AC`, but its actual labeled assembly body ends at `0x8006AC5C` (948 bytes). Another unlabeled body occupies `0x8006AC60..0x8006AF8C` (816 bytes) before `func_8006AF90`. This draft only reconstructs the first body; the broad inventory span is not proof that both are done.

## Inventory snapshot

The bookkeeping refresh reports 1,632 verified functions out of 2,387, 319,600 verified total-code bytes, 299,184 verified game-specific bytes (38.77% of game code), 104 unverified candidates (29,524 bytes), and 296 assembly fallbacks (410,996 bytes). Verified coverage did not change.

No candidate verifier, compiler, or original-source build was run. Only inventory bookkeeping was refreshed. This draft earns no verified credit; it is not a complete or matching decompilation.

## Next work

Recover the unlabeled cabin event body beginning at `0x8006AC60` as a separately documented first draft, then continue with other assembly fallbacks. Preserve the inventory span caveat until function boundaries are reconciled. Do not run candidate verification or builds unless requested.
