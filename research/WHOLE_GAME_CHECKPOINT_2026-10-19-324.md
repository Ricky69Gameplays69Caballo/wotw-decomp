# Whole-game checkpoint 324 — func_800CCDA0 and func_800CCDF4 whole routines

Date: 2026-10-19  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Change

Added two complete 76-byte routines to `research/whole_routine_candidates.cpp`:

- `func_800CCDA0(object, value)`: disables interrupts (0x8008B060), stores the high halfword of `value` to `object+0x1AA` and the low halfword to `object+0x1AC`, sets bit `0x4000` in the word at `object+0x1C`, and restores the interrupt state (0x8008B088).
- `func_800CCDF4(object, value)`: the same with `object+0x1AE`, `object+0x1B0`, and bit `0x8000`.

## Verification

`tools/verify_whole_routine_func_800cca.py` passes **560 pristine-DOL comparisons** across both routines (280 each). Each run compares the full 0x200-byte object block and the interrupt event sequence. `OSDisableInterrupts` is intercepted with a controllable return value, and `OSRestoreInterrupts` is checked against it. The interrupt call targets are decoded from the DOL and asserted.

Report: `build/research/whole-routine-func-800cca-verification.json` (both names in one report, ingested under suite `whole_routine`).

## Build and inventory

- Inventory: **1,496 / 2,385 routines verified** (was 1,494), 297,920 verified bytes (35.96% of game code), 534 assembly fallbacks (462,200 bytes).
- Original-source build succeeds. Kitchen render verification passes 1,536 cases. 13-input reconciliation passes.
- All seven whole routines in `whole_routine_candidates.cpp` were re-verified after the shared file changed.

## Limits

- The build is relocatable and **not a matching DOL**. No boot or gameplay validation was performed.
- The interrupt routines are intercepted, not recovered.
- The assignment is still in progress.

## Next work

- `func_800BAAA4` (84 bytes) tail-calls `func_800BA8A4` with stack-passed arguments; deferred until a stack-argument convention is written for the candidate.
- Other deferred items: `func_8007EDB8` (returns in `r12`), `func_800ABFD0` (MMIO the harness does not map), `func_800C9198` (`OSPanic` with an LR-derived argument), `func_800B6178` (varargs prologue).
