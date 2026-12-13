# Whole-game checkpoint 577 — card status helper draft

Date: 2026-10-24  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0

## Work added

- Added the **UNVERIFIED** `CARDReadSectorStatus_FirstDraft` for
  `func_8009FD8C` (`0x8009FD8C`, 380 bytes) in
  `research/unverified_candidates.cpp`.
- Drafted channel validation, boot guard, interrupt critical section, cached
  block handling, card status helper outcomes, output masks, and table lookup.
  Original OS and card helper calls are exposed as host callbacks.
- Helper semantics and card structure fields remain provisional. No verified
  inventory credit is claimed.
- Latest existing inventory snapshot reports 237 assembly fallbacks and
  1,631 / 2,488 verified routines (38.64%; 298,200 / 771,668 game-specific
  code bytes).

## Verification policy

No build, compiler, test, verifier, emulator, original-code execution, or
inventory regeneration was run. The new code remains **UNVERIFIED**.

## Next work

Continue translating additional remaining assembly fallbacks into unverified
source. Keep existing verified totals distinct from draft progress.
