# OSResumeThread first source draft — UNVERIFIED

Routine: `OSResumeThread` at `0x8008D9C8`, inventory span 648 bytes.

Candidate: `research/unverified_candidates.cpp`, function
`OSResumeThread_UnverifiedDraft` and host `OSResumeThreadHostDraft`.

Assembly-guided behavior represented in this draft:

- Decrement the suspend count, clamp an underflow back to zero, and return the
  previous count. Queue transitions happen only when the count reaches zero.
- For state 1, recompute effective priority from owned mutex waiters, append
  the thread to its ready queue, set the corresponding ready bitmap, and mark
  rescheduling pending.
- For state 4, unlink and priority-reinsert the thread in its wait queue, then
  propagate effective-priority changes along the owner chain.
- If scheduler rescheduling is pending, call the host's `SelectThread(0)` before
  restoring interrupts.

Queue/global-memory access and SDK scheduler routines are represented by host
callbacks. This is a first source draft, explicitly **UNVERIFIED**: it has not
been compiled, linked, compared against the original, or credited in the
inventory. In particular, helper callback semantics and edge-case behavior
remain unconfirmed.

The saved inventory snapshot remains at 237 assembly fallbacks. It was not
regenerated for this draft.
