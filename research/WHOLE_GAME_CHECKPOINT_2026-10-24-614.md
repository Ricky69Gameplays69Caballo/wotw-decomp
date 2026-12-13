# Whole-game decompilation checkpoint 614

- Added `EXICardWrite_UnverifiedDraft` for `func_80090C8C` at `0x80090C8C`
  (540-byte inventory span) in `research/unverified_candidates.cpp`.
- Draft outlines the global card signature gate, interrupt-protected EXI lock,
  LF-to-CR buffer edit, readiness polling, available-space checks, chunked
  transfer, and unlock/return paths.
- Explicitly **UNVERIFIED** and not credited in inventory.
- Saved inventory remains **237 assembly fallbacks / 252,572 bytes**; inventory
  files were not regenerated.
- No build, test, verifier, emulator, or original-code execution was run, per
  the task instruction.
- Details and assumptions: `research/EXI_CARD_WRITE_FIRST_DRAFT.md`.
- Next fallback by address: `func_80090F04` at `0x80090F04` (1,600 bytes).
