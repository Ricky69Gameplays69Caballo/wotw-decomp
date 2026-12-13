# Whole-game decompilation checkpoint 610

- Added `EXIImmExWorker_UnverifiedDraft` for `EXIImmEx` at `0x8008F248`
  (160-byte inventory span) in `research/unverified_candidates.cpp`.
- Draft models transfers in chunks of up to four bytes, immediate transfer
  failure, status polling, pointer/length advancement, and success for a
  completed or zero-length transfer.
- Explicitly **UNVERIFIED** and not credited in inventory. Its dependency
  `func_8008EFEC` is also an unverified draft.
- Saved inventory remains **237 assembly fallbacks / 252,572 bytes**; the
  inventory files were not regenerated.
- No build, test, verifier, emulator, or original-code execution was run, per
  the task instruction.
- Details: `research/EXI_IMM_WORKER_FIRST_DRAFT.md`.
- Next address-ordered fallback from the saved inventory:
  `func_8008F3D4` at `0x8008F3D4` (588 bytes).
