# Whole-game checkpoint 454 — global option validation first draft

Date: 2026-10-24  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Work added

- Added an explicitly **unverified first draft** for `func_80029C74` at `0x80029C74` (424 bytes) in `research/unverified_candidates.cpp`.
- The draft checks the boolean-like configuration words in the global block, two float values against the same lower/upper bounds, the accepted values `-1/60/90/120` for a word enum, the accepted byte values `1/3/5`, and a final byte range of 0 through 5. If invalid, it calls the original reset helper at `0x80029B14`, then returns the validity flag.
- Field names are unknown; the reset helper remains original-DOL code. Floating-point unordered/NaN behavior and any implicit state side effects are not confirmed.
- Added `func_80029C74 = 0x80029C74` to the inventory-only linker map.

## Inventory snapshot

The bookkeeping refresh reports 2,388 functions, 1,632 verified functions, 319,600 verified total-code bytes, 299,184 verified game-specific bytes (38.77%), 106 unverified candidates (29,948 bytes), and 295 assembly fallbacks (410,572 bytes). Verified coverage did not change.

No candidate verifier, compiler, or original-source build was run. Only inventory bookkeeping was refreshed. The draft is not established as correct or matching.

## Next work

Continue drafting remaining arena/gameplay and engine routines with clear assembly structure. Keep new source explicitly marked unverified and avoid all candidate verification and build steps unless requested.
