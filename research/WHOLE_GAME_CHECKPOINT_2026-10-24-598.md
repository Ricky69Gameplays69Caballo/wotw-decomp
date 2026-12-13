# Whole-game decompilation checkpoint 598

- Added `OSThreadReturn_UnverifiedDraft` for the local trampoline at
  `0x8008D728`, complementing the `OSCreateThread` entry draft at
  `0x8008D540`.
- Models detached-thread queue unlinking versus joinable exit-code/state,
  cleanup and waiter-wakeup callbacks, and deferred rescheduling.
- Explicitly **UNVERIFIED**. SDK helper bodies and exception/context semantics
  remain callback abstractions. The inventory count is unchanged.
- Saved snapshot `research/FULL_GAME_PROGRESS.json`: 237 assembly fallbacks,
  252,572 bytes. Snapshot intentionally not regenerated.
- No compiler, build, test, verifier, emulator, or original-code execution was
  run, per the task instruction.
- Details: `research/OS_CREATE_THREAD_FIRST_DRAFT.md`.
