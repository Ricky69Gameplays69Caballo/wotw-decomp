# Whole-game decompilation checkpoint 607

- Added `InitCpp_UnverifiedDraft` for the 84-byte routine at `0x8008E8EC` to
  `research/unverified_candidates.cpp`.
- Draft models iteration over the constructor function-pointer table at
  `0x80189E08` until its null terminator, invoking entries via a host callback.
- Explicitly **UNVERIFIED**; no inventory credit is claimed.
- Saved inventory snapshot still reports 237 assembly fallbacks / 252,572
  bytes. It was not regenerated.
- No build, test, verifier, emulator, or original-code execution was run, per
  the task instruction.
- Details: `research/INIT_CPP_FIRST_DRAFT.md`.
