# Whole-game checkpoint 523 — frontend control-tree first draft

Date: 2026-10-24  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Work added

- Replaced the placeholder body for `func_80023B44` (`0x80023B44`, 1,084 bytes) with an assembly-guided first draft of the resource-backed control-tree initializer, repeated participant records, callback dispatch, layout arrays and resource IDs.
- Added `research/FUNC_80023B44_FIRST_DRAFT.md`; UI field names remain unknown.
- This routine was already counted as candidate source, so the routine inventory remains 1,631 verified, 265 candidate-source and 237 assembly fallbacks out of 2,488. Verified coverage remains 38.64% of game code.

## Verification policy

This is explicitly unverified and unbuilt. No verifier, compiler, build, emulator, or runtime was run.

## Next work

Continue translating the remaining candidate placeholders and assembly fallbacks. Keep every draft marked unverified and report only verified coverage as verified progress.
