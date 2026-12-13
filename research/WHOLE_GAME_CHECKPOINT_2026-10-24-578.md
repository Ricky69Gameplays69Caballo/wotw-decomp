# Whole-game checkpoint 578 — EXI probe helper draft

Date: 2026-10-24  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0

## Work added

- Added `EXIProbeState_FirstDraft` for `func_8008F6E4` (`0x8008F6E4`, 372
  bytes) to `research/unverified_candidates.cpp`.
- The draft models the channel-2 special result, device-record lookup,
  interrupt-protected EXI status branches, reset-bit handling, per-channel
  timer cleanup, and timeout-result path. Register, interrupt, and time
  services are host callbacks.
- This code is explicitly **UNVERIFIED**; callback behavior and exact hardware
  side effects are provisional.
- Latest existing inventory snapshot reports 237 assembly fallbacks and
  1,631 / 2,488 verified routines (38.64%; 298,200 / 771,668 game-specific
  code bytes).

## Verification policy

No build, compiler, test, verifier, emulator, original-code execution, or
inventory regeneration was run.

## Next work

Continue source recovery for remaining assembly fallbacks as explicitly
unverified drafts; keep the existing verified inventory separate.
