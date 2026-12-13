# Whole-game checkpoint 520 — frontend selection handler first draft

Date: 2026-10-24  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Work added

- Replaced the TODO body for `func_80023588` (`0x80023588`, 596 bytes) with a first-draft participant-indexed menu handler covering the child callbacks, action checks, sound effects, selector state and global flag updates, and its return paths.
- Added `research/FUNC_80023588_FIRST_DRAFT.md`; action labels remain raw because the assembly does not establish their user-facing names.
- The function was already tracked as an unverified candidate, so inventory counts remain unchanged.

## Inventory snapshot

2,488 functions; 1,631 verified; 265 candidate-source routines; 237 assembly fallbacks. Verified coverage is unchanged.

## Verification policy

This is an unverified first draft. No verifier, compiler, build, emulator, or runtime was run.

## Next work

Continue translating the remaining frontend and gameplay routines without running verification or builds.
