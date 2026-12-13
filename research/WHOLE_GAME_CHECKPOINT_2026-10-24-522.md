# Whole-game checkpoint 522 — frontend presentation initializer first draft

Date: 2026-10-24  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Work added

- Replaced the TODO for `func_800266F8` (`0x800266F8`, 540 bytes) with a first-draft translation of its resource selection, child setup, geometry resolution, two table walks, state resets, and alpha calls.
- Added `research/FUNC_800266F8_FIRST_DRAFT.md`. Resource table and geometry semantics remain unnamed.
- Also completed `func_80023990` in checkpoint 521 during this continuation.
- Both were already counted as unverified candidates; inventory counts remain unchanged.

## Inventory snapshot

2,488 functions; 1,631 verified; 265 candidate-source routines; 237 assembly fallbacks. Verified coverage is unchanged.

## Verification policy

These are unverified first drafts. No verifier, compiler, build, emulator, or runtime was run.

## Next work

Continue translating remaining candidate TODOs and assembly fallbacks from the pristine assembly. Keep drafts explicit about unknown semantics and do not claim verified coverage.
