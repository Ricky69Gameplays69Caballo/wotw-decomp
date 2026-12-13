# Whole-game checkpoint 582 — CARD read-status draft

Date: 2026-10-24  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0

## Work added

- Added the explicitly **UNVERIFIED** `CARDReadStatus_FirstDraft` for
  `__CARDReadStatus` (`0x8009D860`, 240 bytes) in
  `research/unverified_candidates.cpp`.
- It models the channel selection, command/status transfers, both sync calls,
  accumulated failure handling, and channel deselection. EXI internals remain
  host callbacks.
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
