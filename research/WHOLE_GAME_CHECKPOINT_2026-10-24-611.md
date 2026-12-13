# Whole-game decompilation checkpoint 611

- Added `EXIStatusPoll_UnverifiedDraft` for `func_8008F3D4` at `0x8008F3D4`
  (588-byte inventory span) in `research/unverified_candidates.cpp`.
- Draft covers EXI busy polling, interrupt-protected channel flag handling,
  receive-data copy, low-flag clearing, and the DI/console/card signature
  check.
- Explicitly **UNVERIFIED**; no inventory credit is claimed.
- Saved inventory remains **237 assembly fallbacks / 252,572 bytes**. It was
  not regenerated.
- No build, test, verifier, emulator, or original-code execution was run, per
  the task instruction.
- Details and caveats: `research/EXI_STATUS_POLL_FIRST_DRAFT.md`.
- Next fallback by address: `func_8008F6E4` at `0x8008F6E4` (372 bytes).
