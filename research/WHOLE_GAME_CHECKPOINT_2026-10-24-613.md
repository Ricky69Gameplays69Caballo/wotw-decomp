# Whole-game decompilation checkpoint 613

- Added three explicitly **UNVERIFIED** callback-entry drafts for the
  944-byte assembly region beginning at `0x8008FD90` and ending before
  `EXIInit` at `0x80090140`.
- Draft entrypoints cover event ids `9+3*channel`, `10+3*channel`, and
  `11+3*channel`, including EXI register updates, interrupt masking, callback
  dispatch and the immediate receive-copy path.
- No inventory credit is claimed; the saved inventory remains **237 assembly
  fallbacks / 252,572 bytes** and was not regenerated.
- No build, test, verifier, emulator, or original-code execution was run, per
  the task instruction.
- Details and limitations: `research/EXI_INTERRUPT_REGION_FIRST_DRAFT.md`.
- Next address-ordered fallback: `func_80090C8C` at `0x80090C8C` (540 bytes).
