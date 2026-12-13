# `__OSGetSystemTime` first source draft — UNVERIFIED

Routine: `__OSGetSystemTime` at `0x8008E868`, inventory span 100 bytes.

Candidate: `research/unverified_candidates.cpp`, function
`OSGetSystemTime_UnverifiedDraft` and host `OSGetSystemTimeHostDraft`.

The draft disables interrupts, reads the hardware time through an `OSGetTime`
host callback, adds the 64-bit base stored at `0x800030D8/0x800030DC`, restores
the previous interrupt state, and returns the 64-bit sum.

This source draft is explicitly **UNVERIFIED**. It has not been compiled,
linked, run, compared against the original, or credited in the inventory.

The saved inventory snapshot remains at 237 assembly fallbacks. It was not
regenerated for this draft.
