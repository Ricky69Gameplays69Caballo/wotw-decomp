# Whole-game decompilation checkpoint 590

- Added `OSInitSystemCall_UnverifiedDraft` for `__OSInitSystemCall` at
  `0x8008CE28` (104 bytes) to `research/unverified_candidates.cpp`.
- It models the 0x1C-byte handler copy, 0x100-byte data-cache flush, sync, and
  0x100-byte instruction-cache invalidation using host callbacks.
- Explicitly **UNVERIFIED**; supplied handler bytes and host cache semantics
  are not checked.
- Saved snapshot `research/FULL_GAME_PROGRESS.json`: 237 assembly fallbacks,
  252,572 bytes. Snapshot intentionally not regenerated.
- No compiler, build, test, verifier, emulator, or original-code execution was
  run, per the task instruction.
- Details: `research/OS_INIT_SYSTEM_CALL_FIRST_DRAFT.md`.
