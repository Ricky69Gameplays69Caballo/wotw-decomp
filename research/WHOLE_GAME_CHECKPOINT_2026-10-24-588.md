# Whole-game decompilation checkpoint 588

- Added `OSGetGbsMode_UnverifiedDraft` for `OSGetGbsMode` at `0x8008CCE0`
  (112 bytes) to `research/unverified_candidates.cpp`.
- It models SRAM locking, the cached halfword read at image offset `+0x3C`,
  and the no-writeback `UnlockSram(0, 0x14)` call.
- Explicitly **UNVERIFIED**. Lock-contention pointer behavior remains
  unresolved; the host draft reads from the supplied SRAM image in either
  branch.
- Saved snapshot `research/FULL_GAME_PROGRESS.json`: 237 assembly fallbacks,
  252,572 bytes. Snapshot intentionally not regenerated.
- No compiler, build, test, verifier, emulator, or original-code execution was
  run, per the task instruction.
- Details: `research/OS_GET_GBS_MODE_FIRST_DRAFT.md`.
