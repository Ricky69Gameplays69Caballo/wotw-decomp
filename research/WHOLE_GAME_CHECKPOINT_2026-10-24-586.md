# Whole-game decompilation checkpoint 586

- Added `OSSetWirelessID_UnverifiedDraft` for `OSSetWirelessID` at `0x8008CC34`
  (172 bytes) in `research/unverified_candidates.cpp`.
- The draft models indexed 16-bit SRAM values and the original
  `UnlockSram(commit, 0x14)` call choices. A host-buffer bounds guard is an
  explicit portability addition, not an original behavior claim.
- The draft is explicitly **UNVERIFIED** and is not credited in the saved
  inventory. Lock contention and table bounds remain uncertain.
- Saved snapshot `research/FULL_GAME_PROGRESS.json`: 237 assembly fallbacks,
  252,572 bytes. Snapshot intentionally not regenerated.
- No compiler, build, test, verifier, emulator, or original-code execution was
  run, per the task instruction.
- Details: `research/OS_SET_WIRELESS_ID_FIRST_DRAFT.md`.
