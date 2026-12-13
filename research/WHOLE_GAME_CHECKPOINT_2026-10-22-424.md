# Whole-game checkpoint 424 — func_800A114C record match with flag-gated compares

Date: 2026-10-22  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Change

Added `func_800A114C(argument1, argument2)` (244 bytes) to `research/whole_routine_candidates.cpp`. It saves the word at `argument1+0x10C`, then calls `func_800A0F84(argument1, argument2)`. When that returns -10, it masks the byte at `argument2+0x34` with the byte at `0x80259632`. With bit 0x20 set, a match of the first 4 bytes against the table at `0x801EFB70` and the next 2 bytes against the table's next 2 bytes returns 0. Otherwise, with bit 0x40 set, a match of the first 4 bytes against the table and of `argument2+4` against the saved word's address + 4 (2 bytes) returns 0. Finally, when the result is still -10 and `argument2+0x34` has bit 0x4 set, the result is 0.

## Verification

`tools/verify_whole_routine_func_800a114c.py` passes **96 pristine-DOL comparisons** (30 returned -4, 56 returned 0, 10 returned -10). `func_800A0F84` (verified) is intercepted with its return scripted from -4, -10 and 0; `func_800C91D4` (verified byte compare) is intercepted and computed from memory. All five bl sites are decoded from the DOL and asserted (0x800A1164, 0x800A11A0, 0x800A11B8, 0x800A11E4 and 0x800A11FC). The context, the record, the table, the mask byte and the recorded calls are compared in full. A fixture ordering bug (the match bytes were copied before the table was randomized) was fixed and the verifier rerun.

## Build and inventory

- All 118 whole-routine verifiers pass against the current candidate file.
- Run order: sweep, build, Kitchen render, inventory, reconciliation.
- Inventory: **1,617 / 2,387 functions verified**, 315,344 verified bytes (**38.22% of game code**), 415 assembly fallbacks (444,776 bytes).
- Kitchen render verification passes 1,536 cases; 13-input reconciliation passes at 38.22%.

## Still open

- Hard, skipped under the goal: `PSMTXInverse`, `func_800AE6F4`, `func_800815C8`.
- Next feasible: see the re-rank in the next step (the 244–256-byte group).

## Limits

- The build is relocatable and **not a matching DOL**. No boot or gameplay validation was performed.
- Intercepted callees are not re-executed.
