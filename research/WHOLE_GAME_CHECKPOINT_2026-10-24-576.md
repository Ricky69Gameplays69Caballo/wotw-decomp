# Whole-game checkpoint 576 — animation blend routine draft

Date: 2026-10-24  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0

## Work added

- Added `AnimationBlendRows_QR5_FirstDraft` for `func_800BB9E4` (`0x800BB9E4`,
  308 bytes) to `research/unverified_candidates.cpp`.
- The draft recovers the terminated row-index traversal, per-row sample count,
  source vector and output-index table, base-pose selection, weighted
  interpolation, and packed-vector host callback boundary.
- The original uses Gekko quantization register 5 for packed three-component
  vectors. Its exact conversion and PowerPC floating-point behavior remain
  unimplemented; this code is **UNVERIFIED** and partial.
- The latest existing inventory snapshot reports 237 assembly fallbacks and
  1,631 / 2,488 verified routines. No inventory credit is applied to this
  unverified draft.

## Verification policy

No compilation, build, test, verifier, emulator, original-code execution, or
inventory regeneration was run.

## Next work

Continue decompiling remaining assembly routines as explicitly unverified
source drafts, keeping verified counts distinct.
