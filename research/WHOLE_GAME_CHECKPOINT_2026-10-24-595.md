# Whole-game decompilation checkpoint 595

- Added `SelectThread_UnverifiedDraft` for local routine `SelectThread` at
  `0x8008D2E8` in `research/unverified_candidates.cpp`.
- It models scheduler-depth gating, current-context ownership, requeueing,
  idle-context waiting, ready-priority selection, queue removal, and switch
  callbacks. Its native wait callback can return early; original code waits
  until work becomes ready.
- Explicitly **UNVERIFIED**. It and the other scheduler drafts remain partial
  relative to the inventory's 1,060-byte assembly fallback span.
- Saved snapshot `research/FULL_GAME_PROGRESS.json`: 237 assembly fallbacks,
  252,572 bytes. Snapshot intentionally not regenerated.
- No compiler, build, test, verifier, emulator, or original-code execution was
  run, per the task instruction.
- Details: `research/OS_GET_EFFECTIVE_PRIORITY_FIRST_DRAFT.md`.
