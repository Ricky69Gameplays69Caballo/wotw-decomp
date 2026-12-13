# Whole-game checkpoint 513 — frontend action handler first draft

Date: 2026-10-24  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Work added

- Replaced the TODO body for `func_800270FC` (`0x800270FC`, 580 bytes) with a first-draft translation of its four-participant action polling, dynamic child callbacks, early return actions, sound calls, signed cursor adjustment, and resource reload.
- Added `research/FUNC_800270FC_FIRST_DRAFT.md` with the recovered control flow and unresolved high-level action names.
- The routine was already inventoried as an unverified candidate, so inventory counts remain unchanged.

## Inventory snapshot

2,488 functions; 1,631 verified; 265 candidate-source routines; 237 assembly fallbacks. Verified coverage is unchanged.

## Verification policy

This is an unverified first draft. No verifier, compiler, build, emulator, or runtime was run.

## Next work

Continue translating remaining frontend scene-hierarchy routines or other uncovered game code; preserve draft labels and the no-verification/no-build constraint.
