# Whole-game checkpoint 403 — func_800801D8 aligned guarded setup

Date: 2026-10-20  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Change

Added the complete 164-byte routine `func_800801D8(argument1..argument6)` to `research/whole_routine_candidates.cpp`. It returns -1 unless argument2 and argument3 are both 32-byte aligned. Otherwise it calls `func_80080620`, stores argument6 at 0x801ED394 and argument4 at 0x80183CF4, calls `func_80080064(argument1, argument2, argument3, argument5)`, stores argument3, argument1 and argument2 at 0x801ED390, 0x801ED380 and 0x801ED384, stores 1 at 0x80183CF0, and returns 0.

## Verification

`tools/verify_whole_routine_func_800801d8.py` passes **96 pristine-DOL comparisons**: 56 returned 0 and 40 returned -1. Six random arguments per case, with argument2 and argument3 aligned in about half the cases and misaligned by a nonzero low part in the rest. `func_80080620` and `func_80080064` are both verified routines, and each is intercepted at its DOL call site (0x80080210 and 0x80080234, decoded and asserted). The recorded calls, the return value and the globals at 0x801ED380 through 0x801ED3A0 and 0x80183CF0 through 0x80183CF8 are compared in full.

Report: `build/research/whole-routine-func-800801d8-verification.json`

## Build and inventory

- All 78 whole-routine verifiers pass against the changed candidate file.
- Run order: build, Kitchen render, inventory, reconciliation. Inventory: **1,574 / 2,385 routines verified**, 307,184 verified bytes (**37.16% of game code**), 456 assembly fallbacks (452,936 bytes).
- Kitchen render verification passes 1,536 cases; 13-input reconciliation passes at 37.16%.

## Limits

- The build is relocatable and **not a matching DOL**. No boot or gameplay validation was performed.
- The two callees are intercepted, not re-executed, so the candidate's behaviour is checked only against their recorded argument lists.
