# Whole-game checkpoint 379 — func_80080064 record build and two calls

Date: 2026-10-20  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Change

Added the complete 140-byte routine `func_80080064(argument1, argument2, argument3, argument4)` to `research/whole_routine_candidates.cpp`. It builds a 24-byte record on the stack: byte 0 is 9, halfword `0x1000` is at byte 2, byte 8 is `0x0B` when the word at `0x801ED394` is zero and 9 otherwise, and the big-endian words `argument1`, `argument4` and `argument3` are at bytes `0xC`, `0x10` and `0x14`. It then calls `func_8007FD24(0x18, argument2)` and `func_8007FE60(record, 0x18)`.

## Verification

`tools/verify_whole_routine_func_80080064.py` passes **96 pristine-DOL comparisons** with random arguments and flag zero and nonzero. `func_8007FD24` is intercepted with its arguments compared. `func_8007FE60` is intercepted and the 24 bytes of its record argument are compared by contents at call time, because the record is a stack temporary and its address is not compared. Both call targets are decoded from the DOL and asserted.

Report: `build/research/whole-routine-func-80080064-verification.json`

## Build and inventory

- All 54 whole-routine verifiers pass against the changed candidate file.
- Run order: build, Kitchen render, inventory, reconciliation. Inventory: **1,550 / 2,385 routines verified**, 303,696 verified bytes (**36.71% of game code**), 480 assembly fallbacks (456,424 bytes).
- Kitchen render verification passes 1,536 cases; 13-input reconciliation passes at 36.71%.
- Pristine DOL SHA-1 re-checked: unchanged.

## Limits

- The build is relocatable and **not a matching DOL**. No boot or gameplay validation was performed.
- `func_8007FD24` and `func_8007FE60` are intercepted, not recovered.
