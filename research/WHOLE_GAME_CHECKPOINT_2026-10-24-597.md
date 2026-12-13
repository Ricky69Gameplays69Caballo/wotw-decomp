# Whole-game decompilation checkpoint 597

- Added `OSCreateThread_UnverifiedDraft` for the main `OSCreateThread` entry
  at `0x8008D540` to `research/unverified_candidates.cpp`.
- The draft models argument/priority validation, core thread fields, context
  setup, stack metadata/sentinel, optional exception-save fields, thread-list
  insertion, and interrupt restoration.
- Explicitly **UNVERIFIED** and partial: the inventory's 716-byte span also
  contains local trampoline code at `0x8008D728..0x8008D808`, not covered by
  this draft.
- Saved snapshot `research/FULL_GAME_PROGRESS.json`: 237 assembly fallbacks,
  252,572 bytes. Snapshot intentionally not regenerated.
- No compiler, build, test, verifier, emulator, or original-code execution was
  run, per the task instruction.
- Details: `research/OS_CREATE_THREAD_FIRST_DRAFT.md`.
