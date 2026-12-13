# Whole-game decompilation checkpoint 612

- Added `EXIProbeCheck_UnverifiedDraft` for `func_8008F6E4` at `0x8008F6E4`
  (372-byte inventory span) in `research/unverified_candidates.cpp`.
- Draft covers the channel-2 fast path, interrupt-protected EXI status logic,
  control and scratch-field updates, and a timebase-derived counter branch.
- Explicitly **UNVERIFIED**; no inventory credit is claimed.
- Saved inventory remains **237 assembly fallbacks / 252,572 bytes**. It was
  not regenerated.
- No build, test, verifier, emulator, or original-code execution was run, per
  the task instruction.
- Details and unresolved interpretation: `research/EXI_PROBE_CHECK_FIRST_DRAFT.md`.
- Next address-ordered fallback in the saved inventory:
  `asm_region_8008FD90` at `0x8008FD90` (944 bytes).
