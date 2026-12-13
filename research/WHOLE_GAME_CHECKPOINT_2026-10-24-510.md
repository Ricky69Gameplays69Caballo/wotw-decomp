# Whole-game checkpoint 510 — Haunted proximity trigger first draft

Date: 2026-10-24  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Work added

- Replaced the TODO body for `func_8006D044` (`0x8006D044`, 268 bytes) with a first-draft translation of the two-actor proximity/latch trigger.
- Added `research/FUNC_8006D044_FIRST_DRAFT.md` with the observed offsets, call sequence, and floating-point fidelity caveat.
- The routine was already inventoried as an unverified candidate, so counts remain unchanged.

## Inventory snapshot

2,488 functions; 1,631 verified; 265 candidate-source routines; 237 assembly fallbacks. Verified coverage is unchanged.

## Verification policy

This is an unverified first draft. No verifier, compiler, build, emulator, or runtime was run.

## Next work

Continue with remaining Haunted routines or another uncovered game-code assembly region. Keep all new source explicitly unverified.
