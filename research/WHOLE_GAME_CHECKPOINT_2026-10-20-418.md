# Whole-game checkpoint 418 — func_800C1B00 40-byte copy and call

Date: 2026-10-20  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Change

Added the complete 200-byte routine `func_800C1B00(argument1, argument2, argument3)` to `research/whole_routine_candidates.cpp`. It copies the 20 halfwords (40 bytes) at `argument1 + 0x1C` to `argument2`, in order, then calls `func_800CCE48(argument3, argument2)`. The original's interleaved halfword stores write the same bytes in the same order as a contiguous copy.

## Verification

`tools/verify_whole_routine_func_800c1b00.py` passes **96 pristine-DOL comparisons** with random source, destination and third-argument words. `func_800CCE48` is intercepted with its two arguments recorded in order, and its bl site (0x800C1BB8) is decoded and asserted. The 0x40-byte destination, the 0x80-byte source and the recorded call are compared in full.

Report: `build/research/whole-routine-func-800c1b00-verification.json`

## Build and inventory

- All 94 whole-routine verifiers pass against the changed candidate file.
- Run order: build, Kitchen render, inventory, reconciliation. Inventory: **1,590 / 2,385 routines verified**, 310,120 verified bytes (**37.54% of game code**), 440 assembly fallbacks (450,000 bytes).
- Kitchen render verification passes 1,536 cases; 13-input reconciliation passes at 37.54%.

## Limits

- The build is relocatable and **not a matching DOL**. No boot or gameplay validation was performed.
- `func_800CCE48` is intercepted, not re-executed.
