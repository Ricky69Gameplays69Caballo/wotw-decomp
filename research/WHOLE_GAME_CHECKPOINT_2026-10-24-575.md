# Whole-game checkpoint 575 — Wild West tornado frame orchestration draft

Date: 2026-10-24  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0

## Work added

- Added `WildWest_TornadoAdvancePlayers_PartialDraft` to
  `research/unverified_candidates.cpp`. It joins the previously drafted active
  timer, endpoint motion, and 500+ tick release selection for each marked
  player, using callbacks for the original player methods.
- Event states 0 and 3 force the 0x1F4 release threshold as observed in the
  assembly. Normal active-state processing increments the per-player timer,
  dispatching to endpoint motion through 0x1F3 and to release above it.
- This is **UNVERIFIED** frame orchestration within the still-incomplete
  `func_80077ED4`; it is not a whole-routine conversion.
- Latest existing inventory snapshot: 237 assembly fallbacks; 1,631 / 2,488
  verified routines (38.64%; 298,200 / 771,668 game-specific code bytes). No
  draft-only work is counted as verified progress.

## Verification policy

No compiler, build, test, verifier, emulator, original-code execution, or
inventory generator was run. All newly drafted code remains **UNVERIFIED**.

## Next work

Continue recovering remaining Wild West event branches and other assembly
fallbacks as unverified drafts. Preserve the existing verified inventory
snapshot without regeneration.
