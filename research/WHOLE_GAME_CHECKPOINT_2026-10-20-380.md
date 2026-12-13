# Whole-game checkpoint 380 — func_8009F67C three-helper status code

Date: 2026-10-20  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Change

Added the complete 140-byte routine `func_8009F67C(argument)` to `research/whole_routine_candidates.cpp`. It calls `func_8009EF34(argument)`; if that is negative, it returns it. Otherwise it calls `func_8009F1B8(argument, 0)` and `func_8009F3F8(argument, 0)`, and returns 0 when their sum is 0 and -6 otherwise.

## Verification

`tools/verify_whole_routine_func_8009f67c.py` passes **96 pristine-DOL comparisons**. The three helpers are intercepted with scripted results (negative, zero and small positive values, including the minimum integer) and their arguments are recorded. The return value and the ordered calls are compared. All three call targets are decoded from the DOL and asserted.

Report: `build/research/whole-routine-func-8009f67c-verification.json`

## Build and inventory

- All 55 whole-routine verifiers pass against the changed candidate file.
- Run order: build, Kitchen render, inventory, reconciliation. Inventory: **1,551 / 2,385 routines verified**, 303,836 verified bytes (**36.73% of game code**), 479 assembly fallbacks (456,284 bytes).
- Kitchen render verification passes 1,536 cases; 13-input reconciliation passes at 36.73%.
- Pristine DOL SHA-1 re-checked: unchanged.

## Limits

- The build is relocatable and **not a matching DOL**. No boot or gameplay validation was performed.
- The three helpers are intercepted, not recovered.
