# Whole-game decompilation checkpoint 593

- Added `OSGetEffectivePriority_UnverifiedDraft` for the entry routine at
  `0x8008D0EC` in `research/unverified_candidates.cpp`.
- Also drafted local helper `UnsetRun_UnverifiedDraft` at `0x8008D084` to
  remove a thread from its ready queue and update the priority bitmap.
- It models base-priority lookup and the waiter-queue scan for the lowest
  signed effective priority.
- Explicitly **UNVERIFIED** and partial: the 36-byte entry and 100-byte helper
  are drafted;
  the inventory groups a 1,060-byte fallback span containing other scheduler
  routines that remain untranslated.
- Saved snapshot `research/FULL_GAME_PROGRESS.json`: 237 assembly fallbacks,
  252,572 bytes. Snapshot intentionally not regenerated.
- No compiler, build, test, verifier, emulator, or original-code execution was
  run, per the task instruction.
- Details: `research/OS_GET_EFFECTIVE_PRIORITY_FIRST_DRAFT.md`.
