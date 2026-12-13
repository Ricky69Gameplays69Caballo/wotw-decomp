# Whole-game decompilation checkpoint 602

- Added `OSSleepThread_UnverifiedDraft` for the 236-byte routine at
  `0x8008DDC0` to `research/unverified_candidates.cpp`.
- Draft models current-thread lookup, waiting-state setup, priority-ordered
  queue insertion, rescheduling and interrupt restoration via host callbacks.
- Explicitly **UNVERIFIED**; no inventory credit is claimed.
- Saved inventory snapshot still reports 237 assembly fallbacks / 252,572
  bytes. It was not regenerated.
- No build, test, verifier, emulator, or original-code execution was run, per
  the task instruction.
- Details: `research/OS_SLEEP_THREAD_FIRST_DRAFT.md`.
