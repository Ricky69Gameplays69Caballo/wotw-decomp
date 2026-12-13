# Whole-game checkpoint 389 — func_800B6568 rounded value store with diagnostics

Date: 2026-10-20  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Change

Added the complete 132-byte routine `func_800B6568(argument)` to `research/whole_routine_candidates.cpp`. If the low 15 bits of the argument are nonzero, it reports (`OSReport` at `0x8008A9B4`) and rounds the value to the nearest 0x8000 multiple, `(value + 0x8000) & 0xFFFF8000`. If the result is `0xFFFF` or less, it reports with `0x40` and the value and sets the result to `0x10000`; a larger result is kept. The result is stored to `0x801887C0`.

## Verification

`tools/verify_whole_routine_func_800b6568.py` passes **107 pristine-DOL comparisons**: boundary values around the low-bit and 0xFFFF thresholds (0, 1, 0x7FFF, 0x8000, 0x8001, 0xFFFF, 0x10000, 0x17FFF, 0x18000, 0x80000000, 0xFFFFFFFF) and 96 random values. `OSReport` is intercepted at both call sites, and the arguments of each call are recorded in order. The stored word at `0x801887C0` is compared after each run. Both call targets are decoded from the DOL and asserted.

Two first-attempt errors were caught by the verifier and corrected: the `OSReport` address (decodes to `0x8008A9B4`), and the second clamp condition, which I had inverted (the assembly reports and clamps when the value is `0xFFFF` or less).

Report: `build/research/whole-routine-func-800b6568-verification.json`

## Build and inventory

- All 64 whole-routine verifiers pass against the changed candidate file.
- Run order: build, Kitchen render, inventory, reconciliation. Inventory: **1,560 / 2,385 routines verified**, 305,088 verified bytes (**36.89% of game code**), 470 assembly fallbacks (455,032 bytes).
- Kitchen render verification passes 1,536 cases; 13-input reconciliation passes at 36.89%.
- Pristine DOL SHA-1 re-checked: unchanged.

## Limits

- The build is relocatable and **not a matching DOL**. No boot or gameplay validation was performed.
- `OSReport` is intercepted, not recovered; the diagnostic text is referenced by address only.
