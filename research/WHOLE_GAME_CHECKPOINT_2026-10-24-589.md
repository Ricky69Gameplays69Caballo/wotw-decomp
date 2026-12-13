# Whole-game decompilation checkpoint 589

- Added `OSGetWirelessID_UnverifiedDraft` for `OSGetWirelessID` at
  `0x8008CBB0` (132 bytes) in `research/unverified_candidates.cpp`.
- The draft maps indexed cached SRAM halfword reads and the no-writeback
  `UnlockSram(0, 0x14)` call; it adds a host buffer bounds guard.
- Explicitly **UNVERIFIED**. The assembly's lock-contention base-pointer path
  is not reproduced by the host abstraction.
- Saved snapshot `research/FULL_GAME_PROGRESS.json`: 237 assembly fallbacks,
  252,572 bytes. Snapshot intentionally not regenerated.
- No compiler, build, test, verifier, emulator, or original-code execution was
  run, per the task instruction.
- Details: `research/OS_GET_WIRELESS_ID_FIRST_DRAFT.md`.
