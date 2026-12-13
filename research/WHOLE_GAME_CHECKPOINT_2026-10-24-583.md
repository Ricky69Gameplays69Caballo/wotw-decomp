# Whole-game checkpoint 583 — OS sound mode draft

Date: 2026-10-24  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0

## Work added

- Added explicitly **UNVERIFIED** `OSGetSoundMode_FirstDraft` for
  `OSGetSoundMode` (`0x8008CA8C`, 128 bytes) in
  `research/unverified_candidates.cpp`.
- It models the SRAM lock/interrupt sequence and sound-mode flag read through
  host callbacks. It does not claim full OS/SRAM lifecycle recovery.
- The saved inventory snapshot still reports **237 assembly fallbacks**,
  1,631 / 2,488 verified routines (38.64%; 298,200 / 771,668 game-specific
  code bytes). This draft receives no inventory credit.

## Verification policy

No compiler, build, test, verifier, emulator, original-code execution, or
inventory regeneration was run.

## Next work

Continue drafting uncovered assembly fallbacks as explicitly UNVERIFIED source.
Keep the fallback count tied to the saved inventory snapshot; do not count
drafts as recovered.
