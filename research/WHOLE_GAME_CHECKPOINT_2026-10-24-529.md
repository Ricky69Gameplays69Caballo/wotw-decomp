# Whole-game checkpoint 529 — selector constructor draft

Date: 2026-10-24  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Work added

- Recorded the assembly-guided first draft of `func_80021A6C` (`0x80021A6C`, 1,004 bytes) in `research/unverified_candidates.cpp`.
- Added `research/FUNC_80021A6C_FIRST_DRAFT.md` and corrected the fade constant address to `0x800F23E4` based on the routine's assembly.
- The routine was already part of the candidate-source inventory. The existing inventory snapshot remains 1,631 verified / 2,488 total, 265 unverified candidate-source routines, and 237 assembly fallbacks; verified game-code coverage remains 38.64%.

## Verification policy

This draft is explicitly unverified and unbuilt. No verifier, compiler, build, emulator, or runtime was run. The existing inventory snapshot was not regenerated.

## Next work

Continue translating missing routines from the assembly into clearly labeled unverified candidates. Keep verified coverage separate from source drafts, and do not claim that drafts compile or match the DOL.
