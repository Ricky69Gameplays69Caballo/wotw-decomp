# Whole-game checkpoint 518 — frontend state/resource selector draft

Date: 2026-10-24  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Work added

- Replaced the TODO body for `func_80023314` (`0x80023314`, 96 bytes) with a first-draft translation of its global-state conditional resource selection and state-byte write.
- Added `research/FUNC_80023314_FIRST_DRAFT.md` with the observed global address, object offsets, and unresolved flag meaning.
- The routine was already tracked as an unverified candidate, so inventory totals remain unchanged.

## Inventory snapshot

2,488 functions; 1,631 verified; 265 candidate-source routines; 237 assembly fallbacks. Verified coverage is unchanged.

## Verification policy

This is an unverified first draft. No verifier, compiler, build, emulator, or runtime was run.

## Next work

Continue translating remaining scene-hierarchy and game-state TODOs; keep all additions labeled as first drafts.
