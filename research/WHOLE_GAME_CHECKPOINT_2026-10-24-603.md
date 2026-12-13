# Whole-game decompilation checkpoint 603

- Added `OSWakeupThread_UnverifiedDraft` for the 260-byte routine at
  `0x8008DEAC` to `research/unverified_candidates.cpp`.
- Draft models wait-queue draining, ready-state updates, suspended-thread
  filtering, run-queue append, ready bitmap updates and scheduler handoff.
- Explicitly **UNVERIFIED**; no inventory credit is claimed.
- Saved inventory snapshot still reports 237 assembly fallbacks / 252,572
  bytes. It was not regenerated.
- No build, test, verifier, emulator, or original-code execution was run, per
  the task instruction.
- Details: `research/OS_WAKEUP_THREAD_FIRST_DRAFT.md`.
