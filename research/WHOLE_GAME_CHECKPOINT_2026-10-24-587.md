# Whole-game decompilation checkpoint 587

- Added `OSSetGbsMode_UnverifiedDraft` for `OSSetGbsMode` at `0x8008CD50` in
  `research/unverified_candidates.cpp`.
- The draft models the reserved-value masks, cached SRAM halfword at `+0x3C`,
  and changed/unchanged `UnlockSram` calls. It uses a host buffer-size guard.
- Explicitly **UNVERIFIED**. Lock-contention behavior is unresolved and the
  inventory's 216-byte size does not match the visible symbol through its
  `blr`; no size reconciliation was attempted.
- Saved snapshot `research/FULL_GAME_PROGRESS.json`: 237 assembly fallbacks,
  252,572 bytes. Snapshot intentionally not regenerated.
- No compiler, build, test, verifier, emulator, or original-code execution was
  run, per the task instruction.
- Details: `research/OS_SET_GBS_MODE_FIRST_DRAFT.md`.
