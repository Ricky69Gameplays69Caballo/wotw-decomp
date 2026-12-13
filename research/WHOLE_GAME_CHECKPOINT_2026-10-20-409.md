# Whole-game checkpoint 409 — func_800C44A8 table clear and child teardown

Date: 2026-10-20  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Selection

`func_8009E9D8` (156 bytes) still needs `func_8009EA74` and three callees, so it was not taken. The re-rank showed `func_800C44A8` (164 bytes) as the shallowest unblocked game routine: its three callees (`func_800CEC64`, `func_800CCB28`, `func_800D00C8`) are all verified or SDK.

## Change

Added the complete 164-byte routine `func_800C44A8(argument1)` to `research/whole_routine_candidates.cpp`. It returns when the word at `+0x88` is 2. Otherwise it clears every table entry at `0x8020901C` equal to the object, for the count word at `0x80259790`. When the word at `+4` is nonzero, it calls `func_800CEC64(child, -10000)`, `func_800CCB28(child, 0)` and then `func_800D00C8(object + 8)` when that address is nonzero.

## Verification

`tools/verify_whole_routine_func_800c44a8.py` passes **96 pristine-DOL comparisons**: 14 with the `+0x88` early return, 51 with a child pointer, and the rest with no child. The table holds 0 to 32 entries that are the object, nearby addresses, zero, or random values. The three bl sites are decoded from the DOL and asserted (0x800C451C, 0x800C4528, 0x800C4534), and each callee is intercepted with its arguments recorded in order. The table, the count word, the object block and the recorded calls are compared in full.

Report: `build/research/whole-routine-func-800c44a8-verification.json`

## Build and inventory

- All 84 whole-routine verifiers pass against the changed candidate file.
- Run order: build, Kitchen render, inventory, reconciliation. Inventory: **1,580 / 2,385 routines verified**, 308,156 verified bytes (**37.29% of game code**), 450 assembly fallbacks (451,964 bytes).
- Kitchen render verification passes 1,536 cases; 13-input reconciliation passes at 37.29%.

## Limits

- The build is relocatable and **not a matching DOL**. No boot or gameplay validation was performed.
- The three callees are intercepted, not re-executed.

## Process note

The verifier was first written under a mistyped directory (`Decuments`), which created a stray tree containing only that file. The file was moved to the correct path and the stray tree removed; nothing else was affected.
