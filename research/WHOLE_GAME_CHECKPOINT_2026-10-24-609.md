# Whole-game decompilation checkpoint 609

- Added `EXIImmEx_UnverifiedDraft` for `func_8008EFEC` at `0x8008EFEC`
  (604-byte inventory span) in `research/unverified_candidates.cpp`.
- Draft models EXI channel validation, callback setup and interrupt masking,
  immediate data packing, DMA length, command-register programming, and
  interrupt restore through explicit host callbacks.
- Explicitly **UNVERIFIED**; no inventory credit is claimed.
- Saved inventory snapshot remains at **237 assembly fallbacks / 252,572
  bytes**. It was not regenerated.
- No build, test, verifier, emulator, or original-code execution was run, per
  the task instruction.
- Details and limitations: `research/EXI_IMM_EX_FIRST_DRAFT.md`.
- Next fallback by address after this entry: `EXIImmEx` at `0x8008F248`
  (160 bytes), currently listed as an assembly fallback.
