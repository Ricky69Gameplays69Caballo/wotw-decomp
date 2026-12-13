# Whole-game checkpoint 531 — scene transform draft

Date: 2026-10-24  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Work added

- Added an assembly-guided first draft for `func_800B8D34` (`0x800B8D34`, 464 bytes) to `research/unverified_candidates.cpp`.
- Added `research/FUNC_800B8D34_FIRST_DRAFT.md`. The routine composes a transform into the global matrix buffer and submits it to GX; exact floating-point rounding and GX side effects remain unverified.
- The generated inventory snapshot remains 1,631 verified / 2,488 total, 265 unverified candidate-source routines, and 237 assembly fallbacks; verified game-code coverage remains 38.64%. This new draft is not reflected there because the inventory was not regenerated.

## Verification policy

The new body is explicitly unverified and unbuilt. No verifier, compiler, build, emulator, runtime, or inventory generator was run.

## Next work

Continue translating remaining assembly fallbacks into clearly labeled unverified source drafts. Keep draft counts separate from verified coverage.
