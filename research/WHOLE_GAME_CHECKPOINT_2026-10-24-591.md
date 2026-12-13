# Whole-game decompilation checkpoint 591

- Added `OSInitThread_UnverifiedDraft` for `__OSThreadInit` at `0x8008CE90`
  (344 bytes) to `research/unverified_candidates.cpp`.
- The host-adapted draft covers thread fields, OS context callbacks, low-memory
  current-thread/ready-queue fields, 32 queue headers, scheduler words, and a
  mapped sentinel region.
- Explicitly **UNVERIFIED**; helper and structure semantics remain inferred.
- Saved snapshot `research/FULL_GAME_PROGRESS.json`: 237 assembly fallbacks,
  252,572 bytes. Snapshot intentionally not regenerated.
- No compiler, build, test, verifier, emulator, or original-code execution was
  run, per the task instruction.
- Details: `research/OS_THREAD_INIT_FIRST_DRAFT.md`.
