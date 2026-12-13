# Whole-game checkpoint 584 — CARD async write draft

Date: 2026-10-24  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0

## Work added

- Added explicitly **UNVERIFIED** `CARDWriteAsync_UnverifiedDraft` for
  `func_800A1E50` (`0x800A1E50`, 440 bytes) in
  `research/unverified_candidates.cpp`.
- The draft maps the file-handle validation, sector alignment, directory-row
  check, buffer flush, callback/buffer registration, and asynchronous `0xF1`
  command path. The CARD helper contracts and public API name remain
  unverified.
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
