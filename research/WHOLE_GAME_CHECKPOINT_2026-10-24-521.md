# Whole-game checkpoint 521 — frontend action handler first draft

Date: 2026-10-24  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Work added

- Replaced the TODO for `func_80023990` (`0x80023990`, 436 bytes) with a first-draft translation of its participant loop, action queries, selection state writes, frontend sounds, child-helper dispatch, and return paths.
- Added `research/FUNC_80023990_FIRST_DRAFT.md`. Action IDs retain their numeric labels; user-facing meanings are not established.
- This was already counted as an unverified candidate, so inventory counts remain unchanged.

## Inventory snapshot

2,488 functions; 1,631 verified; 265 candidate-source routines; 237 assembly fallbacks. Verified coverage is unchanged.

## Verification policy

This is an unverified first draft. No verifier, compiler, build, emulator, or runtime was run.

## Next work

Continue translating remaining candidate TODOs and assembly fallbacks from the pristine assembly. Keep drafts explicit about unknown semantics and do not claim verified coverage.
