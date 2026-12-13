# Whole-game checkpoint 574 — Wild West tornado release-selection draft

Date: 2026-10-24  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0

## Work added

- Added `WildWest_TornadoSelectReleasePosition_PartialDraft` to
  `research/unverified_candidates.cpp`, based on the 500+ tick selection and
  release path in `func_80077ED4` (`0x8007876C–0x800789D8`).
- Added `research/WILDWEST_TORNADO_RELEASE_SELECTION_FIRST_DRAFT.md` documenting
  the candidate points, actor-list scan, distance comparisons, fallback vector,
  release callback, and event-marker clear.
- This is a branch-only draft, not a complete routine. The actor-list semantics
  and floating-point edge cases remain provisional.
- The latest existing inventory snapshot reports 237 assembly fallbacks and
  verified totals of 1,631 / 2,488 routines (38.64%; 298,200 / 771,668
  game-specific code bytes). This draft receives no verified conversion credit.

## Verification policy

The new code is explicitly **UNVERIFIED**. No compiler, build, test, verifier,
emulator, original-code execution, or inventory generator was run.

## Next work

Continue translating the remaining `func_80077ED4` branches and then choose
another assembly fallback. Keep draft-only work separate from verified counts.
