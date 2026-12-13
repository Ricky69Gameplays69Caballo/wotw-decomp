# Whole-game checkpoint 362 — func_8008BCB0 interrupt-disabled MMIO clear

Date: 2026-10-20  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Change

Added the complete 72-byte routine `func_8008BCB0(argument)` to `research/whole_routine_candidates.cpp`. It calls `OSDisableInterrupts` (`0x8008B060`, result not restored, as in the original), clears the halfword at `0xCC002002`, calls `ICFlashInvalidate` (`0x80089E0C`), and calls `func_8008BC40` with `argument << 3`.

## Verification

`tools/verify_whole_routine_func_8008bcb0.py` passes **69 pristine-DOL comparisons**: 64 random arguments plus 0, 1, 0x1FFFFFFF, 0x20000000 and 0xFFFFFFFF. `OSDisableInterrupts` is intercepted with a fixed return; `ICFlashInvalidate` and `func_8008BC40` are intercepted with their call order and the `func_8008BC40` argument compared. The halfword window at `0xCC002000` (page mapped as ordinary memory) is compared. All three call targets are decoded from the DOL and asserted.

Report: `build/research/whole-routine-func-8008bcb0-verification.json`

## Build and inventory

- All 42 whole-routine verifiers pass against the changed candidate file.
- Run order: build, Kitchen render, inventory, reconciliation. Inventory: **1,538 / 2,385 routines verified**, 302,240 verified bytes (**36.52% of game code**), 492 assembly fallbacks (457,880 bytes).
- Kitchen render verification passes 1,536 cases; 13-input reconciliation passes at 36.52%.
- Pristine DOL SHA-1 re-checked: unchanged.

## Limits

- The build is relocatable and **not a matching DOL**. No boot or gameplay validation was performed.
- `func_8008BC40` (an OS-range routine), `ICFlashInvalidate` and `OSDisableInterrupts` are intercepted, not recovered. The original does not restore the interrupt state; the candidate matches that.
