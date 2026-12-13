# Whole-game decompilation checkpoint 592

- Added `OSEnableScheduler_UnverifiedDraft` for `OSEnableScheduler` at
  `0x8008D044` in `research/unverified_candidates.cpp`.
- The draft maps the interrupt-protected decrement of SDA scheduler depth
  `0x80259A50` and returns the prior depth.
- Explicitly **UNVERIFIED**. The inventory's 168-byte span extends beyond the
  visible symbol's `blr`, so routine-size attribution is unresolved.
- Saved snapshot `research/FULL_GAME_PROGRESS.json`: 237 assembly fallbacks,
  252,572 bytes. Snapshot intentionally not regenerated.
- No compiler, build, test, verifier, emulator, or original-code execution was
  run, per the task instruction.
- Details: `research/OS_ENABLE_SCHEDULER_FIRST_DRAFT.md`.
