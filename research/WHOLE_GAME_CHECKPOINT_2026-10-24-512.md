# Whole-game checkpoint 512 — frontend helper and participant update drafts

Date: 2026-10-24  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Work added

- Replaced the TODO body for `func_80027340` (`0x80027340`, 32 bytes) with a first-draft one-argument forwarding wrapper to `func_800143B4`.
- Replaced the TODO body for `func_80027360` (`0x80027360`, 288 bytes) with a first-draft translation of the participant bit-mask scan, global refresh call, and language-dependent layout update.
- Added `research/FUNC_80027360_FIRST_DRAFT.md` documenting offsets, behavior, and unresolved table semantics.
- Both routines were already inventoried as unverified candidates, so inventory counts are unchanged.

## Inventory snapshot

2,488 functions; 1,631 verified; 265 candidate-source routines; 237 assembly fallbacks. Verified coverage is unchanged.

## Verification policy

These remain unverified first drafts. No verifier, compiler, build, emulator, or runtime was run.

## Next work

Continue with the remaining frontend scene-hierarchy TODOs or another recoverable game-code routine.
