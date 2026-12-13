# Whole-game decompilation checkpoint 601

- Added `OSSuspendThread_UnverifiedDraft` for the 368-byte routine at
  `0x8008DC50` to `research/unverified_candidates.cpp`.
- Draft captures suspend-count handling, ready-thread removal, active-thread
  reschedule signaling, wait-queue repositioning, owner priority propagation,
  and interrupt restoration through host callbacks.
- Explicitly **UNVERIFIED**; no inventory credit is claimed.
- Saved inventory snapshot still reports 237 assembly fallbacks / 252,572
  bytes. It was not regenerated.
- No build, test, verifier, emulator, or original-code execution was run, per
  the task instruction.
- Details: `research/OS_SUSPEND_THREAD_FIRST_DRAFT.md`.
