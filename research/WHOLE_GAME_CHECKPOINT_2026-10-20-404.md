# Whole-game checkpoint 404 — func_800BF074 object setup and per-entry loop

Date: 2026-10-20  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Change

Added the complete 160-byte routine `func_800BF074(argument1, argument2, argument3)` to `research/whole_routine_candidates.cpp`. It calls `func_800BF4F8` for an object and does nothing when that is null. Otherwise it stores argument2 at `+0x180`, copies the three words of argument3 into `+0x184`, `+0x188` and `+0x18C`, sets `+4` to 1, and calls `func_800C57C0(element, argument2, argument3)` for each entry of the list at `+0x18 + 0x2C`, for `count` entries from `+0x6C`. The loop index is a byte, so counts of 256 or more never terminate.

## Verification

`tools/verify_whole_routine_func_800bf074.py` passes **96 pristine-DOL comparisons**. Counts are 0, 1, 2, random values in 0 to 255, and 255; the object is present in about 85% of cases. `func_800BF4F8` and `func_800C57C0` are intercepted at their DOL call sites (0x800BF08C and 0x800BF0E8, decoded and asserted), and their arguments are recorded in order. The object block, the argument record and the recorded calls are compared in full. The return register is not compared: the original leaves the last call's return value in r3, which is not part of its behaviour.

Report: `build/research/whole-routine-func-800bf074-verification.json`

## Build and inventory

- All 79 whole-routine verifiers pass against the changed candidate file.
- Run order: build, Kitchen render, inventory, reconciliation. Inventory: **1,575 / 2,385 routines verified**, 307,344 verified bytes (**37.18% of game code**), 455 assembly fallbacks (452,776 bytes).
- Kitchen render verification passes 1,536 cases; 13-input reconciliation passes at 37.18%.

## Limits

- The build is relocatable and **not a matching DOL**. No boot or gameplay validation was performed.
- Counts of 256 or more are outside the verified set: the original does not terminate for them.
- Both callees are intercepted, not re-executed.
