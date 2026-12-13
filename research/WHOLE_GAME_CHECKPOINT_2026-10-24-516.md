# Whole-game checkpoint 516 — frontend animation index helper draft

Date: 2026-10-24  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Work added

- Replaced the TODO body for `func_80022B34` (`0x80022B34`, 168 bytes) with a first-draft translation of its two fused float transforms, signed-byte conversions, lookup-table reads, and child resource updates.
- Added `research/FUNC_80022B34_FIRST_DRAFT.md` with the observed addresses, offsets, and remaining unknown data semantics.
- The routine was already in the unverified-candidate inventory; inventory counts remain unchanged.

## Inventory snapshot

2,488 functions; 1,631 verified; 265 candidate-source routines; 237 assembly fallbacks. Verified coverage is unchanged.

## Verification policy

This remains an unverified first draft. No verifier, compiler, build, emulator, or runtime was run.

## Next work

Continue decompiling other missing frontend controls and game routines while preserving the draft-only instruction.
