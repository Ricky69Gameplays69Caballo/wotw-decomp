# Whole-game checkpoint 525 — frontend control-tree drafts

Date: 2026-10-24  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Work added

- Replaced the placeholder body for `func_80023F80` (`0x80023F80`, 756 bytes) with an assembly-guided first draft of its two-team/two-participant widget update and callback flow (checkpoint 524).
- Replaced the placeholder body for `func_80025248` (`0x80025248`, 752 bytes) with an assembly-guided first draft of its team selector, participant child, resource refresh, and callback flow.
- Added `research/FUNC_80023F80_FIRST_DRAFT.md` and `research/FUNC_80025248_FIRST_DRAFT.md`. UI class/field names and indirect callback signatures are inferred and remain unresolved.
- Both routines were already listed as candidate source, so inventory counts remain 1,631 verified routines, 265 candidate-source routines, and 237 assembly fallbacks out of 2,488 total. Verified code coverage remains 38.64%.

## Verification policy

The drafts are explicitly unverified and unbuilt. No verifier, compiler, build, emulator, or runtime was run.

## Next work

Continue translating the remaining routine placeholders and assembly fallbacks. Keep draft source counts separate from verified progress.
