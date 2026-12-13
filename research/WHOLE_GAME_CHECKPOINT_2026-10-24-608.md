# Whole-game decompilation checkpoint 608

- Added `DiscResetWorker_UnverifiedDraft` for the 832-byte routine at
  `0x8008EBB8` to `research/unverified_candidates.cpp`.
- Draft models DVD reset initialization/polling, streamed-audio cancellation,
  disc-header reads, timeout recovery and reload/cache handoff using explicit
  host callbacks.
- Explicitly **UNVERIFIED**; no inventory credit is claimed.
- Saved inventory snapshot still reports 237 assembly fallbacks / 252,572
  bytes. It was not regenerated.
- No build, test, verifier, emulator, or original-code execution was run, per
  the task instruction.
- Details: `research/DVD_RESET_WORKER_FIRST_DRAFT.md`.
