# Whole-game checkpoint 526 — frontend participant-tree first draft

Date: 2026-10-24  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Work added

- Replaced the placeholder body for `func_80024E1C` (`0x80024E1C`, 1,068 bytes) with an assembly-guided first draft covering four layout objects, two team loops, participant selection/cell state, team callbacks, resource IDs, and trailing vtable notifications.
- Added `research/FUNC_80024E1C_FIRST_DRAFT.md`. Control class and field names remain provisional.
- Inventory remains 1,631 verified routines, 265 candidate-source routines, and 237 assembly fallbacks out of 2,488 total; verified code coverage remains 38.64%. This routine was already counted as candidate source.

## Verification policy

The new body is explicitly unverified and unbuilt. No verifier, compiler, build, emulator, or runtime was run.

## Next work

Continue translating missing routines and assembly fallbacks. Keep all drafts explicitly marked unverified and report verified coverage separately.
