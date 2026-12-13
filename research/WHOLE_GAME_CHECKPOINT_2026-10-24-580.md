# Whole-game checkpoint 580 — card transfer setup draft

Date: 2026-10-24  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0

## Work added

- Added the **UNVERIFIED** `CardTransferSetup_UnverifiedDraft` for
  `func_8009DDDC` (`0x8009DDDC`, 436 bytes) in
  `research/unverified_candidates.cpp`.
- It models the card-block gate, callback/context updates, transfer preparation,
  EXI selection, alarm cancellation, and command-specific alarm scheduling.
  OS/EXI/alarm helpers remain callback boundaries, and the budget alarm
  conversion is abstracted.
- Latest existing inventory snapshot reports 237 assembly fallbacks and
  1,631 / 2,488 verified routines (38.64%; 298,200 / 771,668 game-specific
  code bytes). No inventory credit is applied to this unverified draft.

## Verification policy

No compiler, build, test, verifier, emulator, original-code execution, or
inventory regeneration was run.

## Next work

Continue drafting remaining assembly routines as explicitly unverified source;
keep verified metrics distinct.
