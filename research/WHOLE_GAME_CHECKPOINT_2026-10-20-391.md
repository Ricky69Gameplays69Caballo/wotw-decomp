# Whole-game checkpoint 391 — func_800C233C table and state reset

Date: 2026-10-20  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Change

Added the complete 140-byte routine `func_800C233C(argument)` to `research/whole_routine_candidates.cpp`. It resets a 32-entry table at `0x80204A60` (each entry's first word 0 and second word `0xFFFFFFFF`), sets the word at `0x80259788` to 1, zeroes 0x180 bytes at `0x80204C9C` with the SDK `memset` (`0x80082874`), then sets the word at `0x80204C9C` to 1, the word at `0x80204CA4` to the argument, the word at `0x80204CA0` to the word at `0x80259738`, and the word at `0x80259DA8` to `0x00020100`.

## Verification

`tools/verify_whole_routine_func_800c233c.py` passes **96 pristine-DOL comparisons** with random arguments and random region and global contents. The SDK `memset` runs from the DOL in both executions; the routine makes no other calls. The 0x400-byte region from `0x80204A60` and the three small-data globals (`0x80259738`, `0x80259788`, `0x80259DA8`, read through `r13` with base `0x802613A0`) are compared in full. The `memset` call target is decoded from the DOL and asserted.

Report: `build/research/whole-routine-func-800c233c-verification.json`

## Build and inventory

- All 66 whole-routine verifiers pass against the changed candidate file.
- Run order: build, Kitchen render, inventory, reconciliation. Inventory: **1,562 / 2,385 routines verified**, 305,364 verified bytes (**36.93% of game code**), 468 assembly fallbacks (454,756 bytes).
- Kitchen render verification passes 1,536 cases; 13-input reconciliation passes at 36.93%.
- Pristine DOL SHA-1 re-checked: unchanged.

## Limits

- The build is relocatable and **not a matching DOL**. No boot or gameplay validation was performed.
- The meaning of the reset globals (`0x80259738`, `0x80259788`, `0x80259DA8`) is not established here; only their writes are verified.
