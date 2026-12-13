# Whole-game checkpoint 527 — frontend action dispatch first draft

Date: 2026-10-24  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Work added

- Replaced the placeholder body for `func_8002195C` (`0x8002195C`, 272 bytes) with an assembly-guided first draft of participant action gating, selected-slot table dispatch, panel helper calls, and frontend sound playback.
- Added `research/FUNC_8002195C_FIRST_DRAFT.md`. The semantic names of the action IDs and lookup table remain unknown.
- This routine was already listed as candidate source. Inventory remains 1,631 verified, 265 candidate-source routines, and 237 assembly fallbacks out of 2,488 total; verified code coverage remains 38.64%.

## Verification policy

The new body is explicitly unverified and unbuilt. No verifier, compiler, build, emulator, or runtime was run.

## Next work

Continue translating the remaining source placeholders and assembly fallbacks. Keep draft source separate from verified coverage.
