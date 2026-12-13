# Whole-game checkpoint 532 — nested animation stream draft

Date: 2026-10-24  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Work added

- Added an assembly-guided first draft for `func_800BBB18` (`0x800BBB18`, 436 bytes) to `research/unverified_candidates.cpp`.
- Added `research/FUNC_800BBB18_FIRST_DRAFT.md`. It reconstructs a tagged stream parser that allocates nested animation sample/index records. Table semantics and reader/memory ownership contracts remain provisional.
- The generated inventory snapshot remains 1,631 verified / 2,488 total, 265 unverified candidate-source routines, and 237 assembly fallbacks; verified game-code coverage remains 38.64%. This draft is not in the generated inventory because it was not regenerated.

## Verification policy

The new body is explicitly unverified and unbuilt. No verifier, compiler, build, emulator, runtime, or inventory generator was run.

## Next work

Continue translating remaining assembly fallbacks into clearly labeled unverified source drafts. Keep draft counts separate from verified coverage.
