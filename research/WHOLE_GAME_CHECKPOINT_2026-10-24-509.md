# Whole-game checkpoint 509 — Haunted event cleanup first draft

Date: 2026-10-24  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Work added

- Replaced the TODO body for `func_8006CF6C` (`0x8006CF6C`, 216 bytes) with a first-draft C translation of the Haunted event cleanup path.
- The draft sets the event-complete flag and two actor state bytes, removes non-sentinel camera control points, and stops the active event after clearing its handle.
- Added `research/FUNC_8006CF6C_FIRST_DRAFT.md` documenting the observed offsets, service calls, and unresolved types.
- This routine was already inventoried as an unverified candidate, so counts remain unchanged.

## Inventory snapshot

2,488 functions; 1,631 verified; 265 candidate-source routines; 237 assembly fallbacks. Verified coverage is unchanged.

## Verification policy

This is an unverified first draft. No verifier, compiler, build, emulator, or runtime was run.

## Next work

Continue translating remaining game-code assembly routines and preserve the draft-only constraint.
