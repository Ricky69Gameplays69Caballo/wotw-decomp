# OSCancelThread first source draft — UNVERIFIED

Routine: `OSCancelThread` at `0x8008D80C`, inventory span 444 bytes.

Candidate: `research/unverified_candidates.cpp`, function
`OSCancelThread_UnverifiedDraft` and host `OSCancelThreadHostDraft`.

The draft follows the assembly's status dispatch:

- States 0, 3, and values at least 5 restore interrupts and return unchanged.
- State 1 removes a runnable thread only when its suspend count is zero.
- State 2 sets the deferred-reschedule global before the shared exit path.
- State 4 unlinks the thread from its wait queue, then walks the associated
  priority-inheritance chain when it is not suspended.
- The shared path clears its context, removes detached threads from the global
  thread list or marks joinable threads exited, invokes thread cleanup, wakes
  joiners, conditionally selects a thread, then restores interrupts.

Scheduler, context, cleanup, queue-wakeup, priority, and interrupt routines
remain host callbacks. The C++ draft has not been compiled, linked, compared to
the DOL, or credited in the inventory. It is explicitly **UNVERIFIED**.

The saved inventory snapshot remains at 237 assembly fallbacks. No inventory
generator, build, test, or verifier was run for this draft.
