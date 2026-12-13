# Whole-game decompilation checkpoint 605

- Added `OSClearStack_UnverifiedDraft` for the 172-byte routine at
  `0x8008E79C` to `research/unverified_candidates.cpp`.
- Draft models current-thread stack-bottom lookup, stack-pointer boundary,
  replicated fill-byte pattern, and word clearing through host callbacks.
- Explicitly **UNVERIFIED**; no inventory credit is claimed.
- Saved inventory snapshot still reports 237 assembly fallbacks / 252,572
  bytes. It was not regenerated.
- No build, test, verifier, emulator, or original-code execution was run, per
  the task instruction.
- Details: `research/OS_CLEAR_STACK_FIRST_DRAFT.md`.
