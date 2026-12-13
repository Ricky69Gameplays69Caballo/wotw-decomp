# Whole-game checkpoint 505 — Hell arena loader first draft

Date: 2026-10-24  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Work added

- Translated the exported Hell arena loader at `0x8006DC18` into `Func8006DC18_HellLoadInitDraft` in `research/unverified_candidates.cpp`: geometry-name lookup, `0x9C`-stride table selection, object pointer store, and BAD resource load.
- The assembly inventory originally spanned this loader through several following `blr`-delimited blocks as one 1,368-byte fallback. At this checkpoint the split had not yet been added; see checkpoint 506 for the later boundary correction.
- Corrected the geometry lookup call target from the direct branch destination in the assembly (`0x800B6CC8`).
- Updated `research/FUNC_8006DC7C_FIRST_DRAFT.md` to cover the loader and adjacent Hell paths.
- No verifier, compiler, build, emulator, or runtime was run.

## Current inventory snapshot

2,482 cataloged functions; 1,631 verified functions; 258 candidate-source functions; 238 assembly fallbacks. Path-level and partial loader drafts are not included in routine counts.

## Next work

Continue finding missing routines and paths where the assembly can be translated meaningfully. Keep the draft status explicit and avoid verification/build steps.
