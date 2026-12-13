# Whole-game decompilation checkpoint 600

- Added `OSResumeThread_UnverifiedDraft` for the 648-byte routine at
  `0x8008D9C8` to `research/unverified_candidates.cpp`.
- The draft models suspend-count handling, ready/wait queue transitions,
  effective-priority propagation, scheduler bitmap/reschedule updates, and
  interrupt restoration through explicit host callbacks.
- Explicitly **UNVERIFIED**; no inventory credit is claimed.
- Saved inventory snapshot still reports 237 assembly fallbacks / 252,572
  bytes. It was not regenerated.
- No build, test, verifier, emulator, or original-code execution was run, per
  the task instruction.
- Details: `research/OS_RESUME_THREAD_FIRST_DRAFT.md`.
