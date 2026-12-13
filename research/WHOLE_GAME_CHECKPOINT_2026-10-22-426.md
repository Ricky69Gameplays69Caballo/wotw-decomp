# Whole-game checkpoint 426 — func_800CD878 pointer slot cleanup

Date: 2026-10-22  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Change

Added `func_800CD878(argument1)` (292 bytes) to `research/whole_routine_candidates.cpp`. Three passes over the object: six entries of 0x14 bytes at `+0xC`, six at `+0x84`, and (when `+0x120` is nonzero) three words at `+0x124 + 4*j`. Each nonzero slot is passed to the function pointer stored at `0x8025989C` and then cleared. The routine has no return value of its own; r3 is whatever the last callee left, so the candidate returns nothing.

## Verification

`tools/verify_whole_routine_func_800cd878.py` passes **96 pristine-DOL comparisons**. The indirect callee is a fixture hook address stored at `0x8025989C`; every call is recorded in order. The 0x200-byte object block and the recorded calls are compared in full; the return register is not compared. Every case made at least one call, so the no-call path is not separately exercised.

Report: `build/research/whole-routine-func-800cd878-verification.json`

## Build and inventory

- All 120 whole-routine verifiers pass against the current candidate file.
- Run order: sweep, build, Kitchen render, inventory, reconciliation.
- Inventory: **1,619 / 2,387 functions verified**, 315,912 verified bytes (**38.29% of game code**), 413 assembly fallbacks (444,208 bytes).
- Kitchen render verification passes 1,536 cases; 13-input reconciliation passes at 38.29%.

## Limits

- The build is relocatable and **not a matching DOL**. No boot or gameplay validation was performed.
- The indirect callee is a fixture hook, not the game's real function.
