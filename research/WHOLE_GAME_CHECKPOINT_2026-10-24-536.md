# Whole-game checkpoint 536 — frontend progress conversion draft

Date: 2026-10-24  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Work added

- Added an assembly-guided draft for `func_800C12CC` (`0x800C12CC`, 436 bytes) to `research/unverified_candidates.cpp`.
- Added `research/FUNC_800C12CC_FIRST_DRAFT.md`. The draft records the frontend gates and stores, indexed record selection, ratio/remainder calculation and callback. Floating-point conversion and exact global semantics remain provisional.
- Verified progress is unchanged at 1,631 / 2,488 routines and 38.64% of game-code bytes. The checked-in generated inventory remains stale relative to draft-only checkpoints 530–536 and was not regenerated.
- The existing inventory snapshot reports 265 unverified candidate-source routines and 237 assembly fallbacks. The newly added draft is not included in those generated totals.

## Verification policy

The new body is explicitly unverified and unbuilt. No verifier, compiler, build, emulator, runtime, or inventory generator was run.

## Next work

Continue translating remaining assembly fallbacks into source drafts marked UNVERIFIED. Keep draft estimates separate from verified counts and coverage.
