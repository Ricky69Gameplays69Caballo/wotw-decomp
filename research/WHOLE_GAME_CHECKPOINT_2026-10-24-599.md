# Whole-game decompilation checkpoint 599

- Added `OSCancelThread_UnverifiedDraft` for the 444-byte routine at
  `0x8008D80C` to `research/unverified_candidates.cpp`.
- Draft models the thread-state dispatch, wait-queue unlink, priority
  inheritance propagation, detached-thread unlink versus joinable exit state,
  cleanup, waiter wakeup, deferred reschedule and interrupt restoration.
- Explicitly **UNVERIFIED**; host callback behavior and all semantics remain
  untested. No inventory credit is claimed.
- Saved inventory snapshot still reports 237 assembly fallbacks / 252,572
  bytes. It was not regenerated.
- No build, test, verifier, emulator, or original-code execution was run, per
  the task instruction.
- Details: `research/OS_CANCEL_THREAD_FIRST_DRAFT.md`.
