# Whole-game checkpoint 459 — sprite and lookup initialization first draft

Date: 2026-10-24  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Work added

- Added an explicitly **unverified first draft** for `func_8000A85C` at `0x8000A85C` (756 bytes).
- The draft initializes a 256-byte glyph/character lookup map, calls the independent-shader lookup, fills 124 0x10-byte records from a 5-byte static table, writes object parameters, initializes a second 256-byte map, fills 50 additional records, and binds six embedded C2DSprite objects to the shared GDS and six shader-name strings.
- Field names and table semantics remain inferred. Shader lookup and sprite setup calls remain dependencies on original DOL routines. This has not been compiled or checked against the DOL.
- Added an inventory-only symbol/address association in `research/unverified_candidates.ld`.

## Inventory snapshot

The refreshed inventory reports 2,388 functions, 1,632 verified functions, 319,600 verified total-code bytes, 299,184 verified game-specific bytes (38.77%), 111 unverified candidates (32,324 bytes), and 290 assembly fallbacks (408,196 bytes). Verified coverage did not change.

No candidate verifier, compiler, or original-source build was run. Only inventory bookkeeping was refreshed. The draft remains unverified and does not claim matching decompilation.

## Next work

Continue converting missing engine, gameplay, arena and renderer assembly into first drafts. Preserve the explicit unverified status and do not run candidate verifiers or builds unless requested.
