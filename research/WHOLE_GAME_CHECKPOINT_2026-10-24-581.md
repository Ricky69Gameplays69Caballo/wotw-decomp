# Whole-game checkpoint 581 — CARD mount async draft

Date: 2026-10-24  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0

## Work added

- Added the explicitly **UNVERIFIED** `CARDMountAsync_FirstDraft` for
  `func_800A0450` (`0x800A0450`, 416 bytes) to
  `research/unverified_candidates.cpp`.
- The draft covers channel and global-state gates, reservation under an
  interrupt mask, CARD block field setup, work-area preparation, alarm
  cancellation, callback registration, and the final completion-helper call.
- OS/CARD services use host callbacks; callback identities and service
  semantics still need review. No verifier or executable behavior is claimed.
- The latest saved inventory snapshot remains at **237 assembly fallbacks**,
  1,631 / 2,488 verified routines (38.64%; 298,200 / 771,668 game-specific
  code bytes). This draft receives no inventory credit.

## Verification policy

No compiler, build, test, verifier, emulator, original-code execution, or
inventory regeneration was run.

## Next work

Continue drafting uncovered assembly fallbacks as explicitly UNVERIFIED source,
and keep the fallback count tied to the saved inventory snapshot until the user
asks for verification or inventory regeneration.
