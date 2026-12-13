# Whole-game decompilation checkpoint 594

- Added `SetEffectivePriority_UnverifiedDraft` for the local scheduler routine
  at `0x8008D128` to `research/unverified_candidates.cpp`.
- It models the state-1 ready-queue migration and the state-2/4 waiter-queue
  unlink, signed-priority reorder, and waiting-owner return path through host
  memory callbacks.
- Explicitly **UNVERIFIED**. This and prior drafts cover only parts of the
  inventory's 1,060-byte `__OSGetEffectivePriority` fallback span; other local
  routines, including `SelectThread`, remain untranslated.
- Saved snapshot `research/FULL_GAME_PROGRESS.json`: 237 assembly fallbacks,
  252,572 bytes. Snapshot intentionally not regenerated.
- No compiler, build, test, verifier, emulator, or original-code execution was
  run, per the task instruction.
- Details: `research/OS_GET_EFFECTIVE_PRIORITY_FIRST_DRAFT.md`.
