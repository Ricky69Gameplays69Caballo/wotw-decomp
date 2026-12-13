# Whole-game continuation checkpoint 616 — unverified SI polling registration

## Objective and limits

Continue replacing assembly fallbacks with readable source drafts. New source
is explicitly **UNVERIFIED**. No compiler, verifier, emulator, DOL routine, or
original-source build was run during this checkpoint.

## Added

- Added `SIRegisterPollingHandler` for `0x800915DC` (204 bytes) to
  `research/whole_routine_candidates.cpp`.
- The draft models interrupt exclusion, duplicate detection, insertion into a
  four-word table, polling-worker notification and full-table failure.
- Details and assumptions: `research/SI_REGISTER_POLLING_HANDLER_FIRST_DRAFT.md`.

## Inventory accounting

The saved snapshot `research/FULL_GAME_PROGRESS.json` remains unchanged at
**237 assembly fallbacks** (252,572 bytes). This draft receives no count or byte
credit.

## Resume point

Next by address: `SIInit` at `0x8009179C` (180 bytes), in
`asm/text_0x80079644.s`. Continue static reading only and mark candidate source
**UNVERIFIED**.
