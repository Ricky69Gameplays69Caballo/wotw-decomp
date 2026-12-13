# Whole-game checkpoint 517 — frontend child setup drafts

Date: 2026-10-24  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Work added

- Replaced the TODO body for `func_800237DC` (`0x800237DC`, 228 bytes) with a first-draft child reset, participant-state updates, selection handling, and callback invocation.
- Replaced the TODO body for `func_800238C0` (`0x800238C0`, 208 bytes) with a first-draft setup for its child and sub-control, fixed layout values, participant selection, and callbacks.
- Added `research/FUNC_800237DC_FIRST_DRAFT.md` and `research/FUNC_800238C0_FIRST_DRAFT.md` documenting observed offsets and unresolved component semantics.
- Both routines were already inventoried as unverified candidates, so totals remain unchanged.

## Inventory snapshot

2,488 functions; 1,631 verified; 265 candidate-source routines; 237 assembly fallbacks. Verified coverage is unchanged.

## Verification policy

These are unverified first drafts. No verifier, compiler, build, emulator, or runtime was run.

## Next work

Continue with remaining menu/control routines and larger game-state code; keep additions explicitly labeled as drafts.
