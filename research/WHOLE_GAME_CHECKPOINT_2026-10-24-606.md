# Whole-game decompilation checkpoint 606

- Added `OSGetSystemTime_UnverifiedDraft` for the 100-byte routine at
  `0x8008E868` to `research/unverified_candidates.cpp`.
- Draft models interrupt-protected hardware-time retrieval, addition of the
  stored 64-bit base, and interrupt restoration.
- Explicitly **UNVERIFIED**; no inventory credit is claimed.
- Saved inventory snapshot still reports 237 assembly fallbacks / 252,572
  bytes. It was not regenerated.
- No build, test, verifier, emulator, or original-code execution was run, per
  the task instruction.
- Details: `research/OS_GET_SYSTEM_TIME_FIRST_DRAFT.md`.
