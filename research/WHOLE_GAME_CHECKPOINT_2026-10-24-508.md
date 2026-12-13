# Whole-game checkpoint 508 — Haunted event wrapper first draft

Date: 2026-10-24  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Work added

- Replaced the TODO body for `func_8006CF38` (`0x8006CF38`, 52 bytes) with a first-draft C translation. It loads the game-global service pointer at offset `0x2D894` and calls `func_8007B9F8` with the incoming object plus `0xDC`.
- Added `research/FUNC_8006CF38_FIRST_DRAFT.md` with the assembly evidence and the unresolved service/payload type names.
- The existing inventory already counted this address among its unverified candidates, so candidate and fallback counts do not change.

## Inventory snapshot

2,488 functions; 1,631 verified; 265 candidate-source routines; 237 assembly fallbacks. Verified coverage is unchanged.

## Verification policy

This is explicitly a first draft. No verifier, compiler, build, emulator, or runtime was run.

## Next work

Continue translating remaining game-code assembly routines, preserving explicit draft labels and the no-verification/no-build constraint.
