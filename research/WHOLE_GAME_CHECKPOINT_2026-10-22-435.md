# Whole-game checkpoint 435 — func_800AE944, func_800BC040

Date: 2026-10-22  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Changes

- `func_800AE944(argument1, argument2)` (slot reset walker, 0x800AE944). It finds the first slot at or after 2 whose word is 0x000000FF, then resets the rows that match the key at argument1+0x30 and clears the matching halfword triples. The two arrays are cleared with the cache helper 0x80089D50. Returns the reset count.
- `func_800BC040(argument1)` (float table rebuild, 0x800BC040). It rebuilds the float tables at 0x801F9340 to 0x801F937C from the record at *0x801F9330, scaled by 0x800F8690 or 0x800F8694 according to the result of func_800B6E08 (which receives argument1).

## Verification

- `tools/verify_whole_routine_func_800ae944.py`: 96 pristine-DOL comparisons PASS. The routine's cache helper 0x80089D50 is decoded at 0x800AEA38 and 0x800AEA44 and intercepted in both machines. Reset counts range from 0 to 59.
- `tools/verify_whole_routine_func_800bc040.py`: 96 pristine-DOL comparisons PASS. func_800B6E08 is decoded at 0x800BC050, intercepted, and given a scripted return of 1, 0, 2 or -1. Its side effects are not modelled.

## Build and inventory

- Sweep: 129 whole-routine verifiers run, 0 failures.
- Build: `tools/build_original.py` succeeded.
- Kitchen render: 1,536 pristine-DOL cases pass.
- Inventory: **1,628 / 2,387 functions verified**, 318,380 verified bytes (**38.61% of game code**), 404 assembly fallbacks (441,740 bytes).
- Reconcile: 38.61% verified, 61.39% remaining.

## Limits

- The build is relocatable and **not a matching DOL**. No boot or gameplay validation was performed.
- Intercepted callees (func_80089D50, func_800B6E08) are not re-executed.
- The goal is not complete: 404 assembly fallbacks remain, and the hard list is still open.
