# Whole-game checkpoint 464 — Market particle update first draft

Date: 2026-10-24  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Work added

- Added an explicitly **unverified first draft** for `func_800713C0` at `0x800713C0` (1,436 bytes), in the Market arena subsystem.
- The draft follows the three outer passes and 25-entry 0x2C-stride particle traversal, performs target-directed movement and randomized velocity updates, handles proximity/state transitions, then calls the original final helper.
- Particle record semantics, overlapping loop behavior, and several force/threshold expressions remain provisional. It retains DOL calls to `0x80071E5C`, `0x800037C0`, `0x80004B70`, and `0x8007195C`. It has not been compiled or compared with the original.

## Inventory snapshot

The refreshed inventory reports 2,391 total functions, 1,631 verified functions, 318,616 verified total-code bytes, and 298,200 verified game-specific bytes (38.64%). There are 118 unverified candidates (38,376 bytes) and 287 assembly fallbacks (403,128 bytes).

The verified count and bytes remain one function / 984 bytes below checkpoint 460. That inventory discrepancy remains unresolved and is not a verification result. No candidate verifier, compiler, original-source build, or runtime was run; only inventory bookkeeping was refreshed.

## Next work

Continue drafting missing game-specific gameplay and arena routines. Treat the Market particle source as a first draft until reviewed and verified in a later, separately authorized step.
