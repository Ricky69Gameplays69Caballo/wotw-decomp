# Whole-game checkpoint 515 — frontend aggregation and child setup drafts

Date: 2026-10-24  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Work added

- Replaced the TODO body for `func_80026E5C` (`0x80026E5C`, 184 bytes) with a first-draft participant-table bit-mask scan and global helper call.
- Replaced the TODO body for `func_80026F14` (`0x80026F14`, 488 bytes) with a first-draft initializer for three frontend resources and their callback/layout setup.
- Added routine notes in `research/FUNC_80026E5C_FIRST_DRAFT.md` and `research/FUNC_80026F14_FIRST_DRAFT.md`.
- Both functions were already tracked as unverified candidates; inventory totals remain unchanged.

## Inventory snapshot

2,488 functions; 1,631 verified; 265 candidate-source routines; 237 assembly fallbacks. Verified coverage is unchanged.

## Verification policy

These are unverified first drafts. No verifier, compiler, build, emulator, or runtime was run.

## Next work

Continue on the remaining frontend menu/controller TODO routines and larger event-state routines.
