# Whole-game decompilation checkpoint 596

- Added `OSReschedule_UnverifiedDraft` for `__OSReschedule` at `0x8008D510`
  (48 bytes) in `research/unverified_candidates.cpp`.
- It checks the deferred-reschedule SDA flag and conditionally dispatches
  `SelectThread_UnverifiedDraft(0)`.
- Explicitly **UNVERIFIED**; it depends on the separately unverified scheduler
  translation and is not credited in the saved inventory.
- Saved snapshot `research/FULL_GAME_PROGRESS.json`: 237 assembly fallbacks,
  252,572 bytes. Snapshot intentionally not regenerated.
- No compiler, build, test, verifier, emulator, or original-code execution was
  run, per the task instruction.
- Details: `research/OS_RESCHEDULE_FIRST_DRAFT.md`.
