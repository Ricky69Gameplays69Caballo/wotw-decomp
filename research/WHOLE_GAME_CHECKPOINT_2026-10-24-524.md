# Whole-game checkpoint 524 — frontend control-tree update first draft

Date: 2026-10-24  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Work added

- Replaced the placeholder body for `func_80023F80` (`0x80023F80`, 756 bytes) with an assembly-guided draft of its two-team/two-participant widget update, child-state writes, indirect callback sequence, resource refresh, and trailing control updates.
- Added `research/FUNC_80023F80_FIRST_DRAFT.md`. Widget class/field names and callback signatures remain inferred.
- This function was already counted as candidate source, so inventory totals remain 1,631 verified, 265 candidate-source routines, and 237 assembly fallbacks out of 2,488. Verified coverage remains 38.64%.

## Verification policy

This draft is explicitly unverified and unbuilt. No verifier, compiler, build, emulator, or runtime was run.

## Next work

Continue translating missing routines or candidate placeholders. Keep all new bodies marked unverified and keep verified coverage separate from draft-source counts.
