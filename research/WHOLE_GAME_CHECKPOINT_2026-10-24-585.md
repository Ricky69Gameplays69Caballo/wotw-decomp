# Whole-game decompilation checkpoint 585

- Added `OSSetSoundMode_UnverifiedDraft` for `OSSetSoundMode` at `0x8008CB0C`
  (164 bytes) to `research/unverified_candidates.cpp`.
- Source interpretation: SRAM cached byte `+0x11`, bit `0x04`, is compared and
  updated under the SRAM lock; changed values request commit with
  `UnlockSram(1, 0)`, unchanged values use `UnlockSram(0, 0)`.
- The draft is explicitly **UNVERIFIED** and is not credited in the saved
  inventory.
- Saved snapshot `research/FULL_GAME_PROGRESS.json`: 237 assembly fallbacks,
  252,572 bytes. Snapshot intentionally not regenerated.
- No compiler, build, test, verifier, emulator, or original-code execution was
  run, per the task instruction.
- Details: `research/OS_SET_SOUND_MODE_FIRST_DRAFT.md`.
