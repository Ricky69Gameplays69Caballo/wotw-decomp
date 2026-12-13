# Whole-game checkpoint 393 — func_800B1B50 byte-packing debug report

Date: 2026-10-20  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Change

Added the complete 144-byte routine `func_800B1B50(argument, value4)` to `research/whole_routine_candidates.cpp`. It packs four bytes from the record at `argument+0x14` (bytes `+4..+7`; the first three sign-extended, the last zero-extended) into one word, then calls `OSReport(0x800F7A60, value4, &word, *(argument+0xC), *(*(argument+0x10)+0x24))`. `value4` is the caller's `r4`, which the routine passes through unchanged.

## Verification

`tools/verify_whole_routine_func_800b1b50.py` passes **96 pristine-DOL comparisons**: random record bytes (including sign-extension cases), random argument fields, and a random caller `r4`. `OSReport` (`0x8008A9B4`) is intercepted; its five arguments are recorded in order, and the packed word is read by its contents at call time, since its stack address differs between executions. The call target is decoded from the DOL and asserted.

Report: `build/research/whole-routine-func-800b1b50-verification.json`

## Build and inventory

- All 68 whole-routine verifiers pass against the changed candidate file.
- Run order: build, Kitchen render, inventory, reconciliation. Inventory: **1,564 / 2,385 routines verified**, 305,648 verified bytes (**36.96% of game code**), 466 assembly fallbacks (454,472 bytes).
- Kitchen render verification passes 1,536 cases; 13-input reconciliation passes at 36.96%.
- Pristine DOL SHA-1 re-checked: unchanged.

## Limits

- The build is relocatable and **not a matching DOL**. No boot or gameplay validation was performed.
- `OSReport` is intercepted, not recovered; the format string is referenced by address only.
- The routine's second argument (`r4`) is taken from the caller, as in the original; the candidate's signature reflects that.
