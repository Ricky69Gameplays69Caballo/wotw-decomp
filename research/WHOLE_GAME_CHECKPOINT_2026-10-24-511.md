# Whole-game checkpoint 511 — Haunted scene-object routine first draft

Date: 2026-10-24  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Work added

- Replaced the TODO body for `func_8006D9F8` (`0x8006D9F8`, 536 bytes) with a first-draft C translation of its seven-object rotation/render loop and timed secondary geometry group.
- Added `research/FUNC_8006D9F8_FIRST_DRAFT.md` describing the recovered loop, timer windows, and unresolved field semantics.
- The routine was already inventoried as an unverified candidate, so inventory counts do not change.

## Inventory snapshot

2,488 functions; 1,631 verified; 265 candidate-source routines; 237 assembly fallbacks. Verified coverage is unchanged.

## Verification policy

This is an unverified first draft. No verifier, compiler, build, emulator, or runtime was run.

## Next work

Continue translating remaining game-code assembly routines without changing the no-verification/no-build constraint.
