# Whole-game checkpoint 369 — func_800BF1DC conditional random setup

Date: 2026-10-20  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Change

Added the complete 128-byte routine `func_800BF1DC()` to `research/whole_routine_candidates.cpp`. It calls `func_800C023C` with `0x800BF9A8` in `r7`. If the result is zero it returns 0. Otherwise it takes `rand()` forced to be odd, zeroes the 0x400-byte block at `0x80254C78` with the SDK `memset`, calls `func_800BFD04` with the value, then `func_800BD464` and `func_800BCF60`, and returns 1.

## Verification

`tools/verify_whole_routine_func_800bf1dc.py` passes **96 pristine-DOL comparisons**: the status result of `func_800C023C` is zero, one, or random, with a random `rand()` value and random block contents. `func_800C023C`, `rand`, `func_800BFD04`, `func_800BD464` and `func_800BCF60` are intercepted at their call boundaries; the `memset` runs from the DOL. The ordered events, their arguments, the return value and the 0x400-byte block are compared. Every call target is decoded from the DOL and asserted.

Two decode-time errors were caught and corrected before any pass: the `rand` address (`0x800827AC`, not `0x800823AC`) and the verifier's first call-site table.

Report: `build/research/whole-routine-func-800bf1dc-verification.json`

## Build and inventory

- All 49 whole-routine verifiers pass against the changed candidate file.
- Run order: build, Kitchen render, inventory, reconciliation. Inventory: **1,545 / 2,385 routines verified**, 303,028 verified bytes (**36.62% of game code**), 485 assembly fallbacks (457,092 bytes).
- Kitchen render verification passes 1,536 cases; 13-input reconciliation passes at 36.62%.
- Pristine DOL SHA-1 re-checked: unchanged.

## Limits

- The build is relocatable and **not a matching DOL**. No boot or gameplay validation was performed.
- `func_800C023C` is intercepted with only its `r7` argument recorded; entry registers `r3..r6` are zero in both runs, so the other argument registers are not tested against a real caller.
- `func_800BFD04`, `func_800BD464` and `func_800BCF60` are intercepted, not recovered.
