# Whole-game checkpoint 385 — func_800808D8 MMIO register setup

Date: 2026-10-20  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Change

Added the complete 136-byte routine `func_800808D8(argument)` to `research/whole_routine_candidates.cpp`. It calls `func_80080894`, writes `0x12000000` to `0xCC006008`, `0` to `0xCC00600C`, `0x20` to `0xCC006010` and `0xCC006018`, the argument to `0xCC006014`, and `3` to `0xCC00601C`, then calls `func_800808B4`.

## Verification

`tools/verify_whole_routine_func_800808d8.py` passes **67 pristine-DOL comparisons**: 64 random arguments plus 0, 1 and all-ones. `func_80080894` and `func_800808B4` are intercepted with their call order recorded. The hardware page `0xCC000000` is mapped as ordinary memory, and the 32-byte window `0xCC006000..0xCC006020` is compared after each run. Both call targets are decoded from the DOL and asserted.

Report: `build/research/whole-routine-func-800808d8-verification.json`

## Build and inventory

- All 60 whole-routine verifiers pass against the changed candidate file.
- Run order: build, Kitchen render, inventory, reconciliation. Inventory: **1,556 / 2,385 routines verified**, 304,544 verified bytes (**36.82% of game code**), 474 assembly fallbacks (455,576 bytes).
- Kitchen render verification passes 1,536 cases; 13-input reconciliation passes at 36.82%.
- Pristine DOL SHA-1 re-checked: unchanged.

## Limits

- The build is relocatable and **not a matching DOL**. No boot or gameplay validation was performed.
- MMIO hardware effects are not modeled; the window is checked as memory only.
- `func_80080894` (which writes a special-purpose processor register) and `func_800808B4` are intercepted, not recovered.
