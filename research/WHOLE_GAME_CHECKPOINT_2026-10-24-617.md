# Whole-game continuation checkpoint 617 — unverified SI initialization

## Objective and limits

Continue replacing assembly fallbacks with readable source drafts. New source
is explicitly **UNVERIFIED**. No compiler, verifier, emulator, DOL routine, or
original-source build was run during this checkpoint.

## Added

- Added `SIInit` for `0x8009179C` (180 bytes) to
  `research/whole_routine_candidates.cpp`.
- The candidate initializes four SI record sentinels, calls the SI sampling
  setup, polls/acknowledges SI status, installs the interrupt handler and
  primes channel type queries.
- Details and assumptions:
  `research/SI_INIT_FIRST_DRAFT.md`.

## Inventory accounting

The saved snapshot `research/FULL_GAME_PROGRESS.json` remains unchanged at
**237 assembly fallbacks** (252,572 bytes). This draft receives no count or byte
credit.

## Resume point

Next by address: `func_80091850` at `0x80091850` (524 bytes), in
`asm/text_0x80079644.s`. Continue static reading only and mark candidate source
**UNVERIFIED**.
