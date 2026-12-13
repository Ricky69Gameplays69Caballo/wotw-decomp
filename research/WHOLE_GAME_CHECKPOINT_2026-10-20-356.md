# Whole-game checkpoint 356 — func_800B4048 table allocation

Date: 2026-10-20  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Change

Added the complete 124-byte routine `func_800B4048` to `research/whole_routine_candidates.cpp`. It clears `0x801886BC`, allocates `count × 0x4C` bytes (count at `0x801888E8`) with `PSR_Malloc` (`0x800B9E80`, alignment `0x10`), stores the pointer to `0x801886B8`, clears the block with the SDK `memset` (`0x80082874`), calls the verified `func_800B3F54` when the word at `0x801886C0` is zero, and calls `func_800B4018` (`0x800B4018`).

## Verification

`tools/verify_whole_routine_func_800b4048.py` passes **82 pristine-DOL comparisons**: counts 0 through 8 with flag 0 and 1, plus 64 random cases. `PSR_Malloc` is intercepted with its three arguments compared and a scripted RAM pointer returned. `func_800B3F54` and `func_800B4018` are intercepted with call order compared. `memset` runs from the DOL. The stored pointer, the flag, the cleared word and the 0x300-byte allocated region are compared in full. All four call targets are decoded from the DOL and asserted.

Report: `build/research/whole-routine-func-800b4048-verification.json`

## Build and inventory

- All 37 whole-routine verifiers pass against the changed candidate file.
- Run order: build, Kitchen render, inventory, reconciliation. Inventory: **1,533 / 2,385 routines verified**, 301,764 verified bytes (**36.46% of game code**), 497 assembly fallbacks (458,356 bytes).
- Kitchen render verification passes 1,536 cases; 13-input reconciliation passes at 36.46%.
- Pristine DOL SHA-1 re-checked: unchanged.

## Limits

- The build is relocatable and **not a matching DOL**. No boot or gameplay validation was performed.
- `PSR_Malloc` and `func_800B4018` are intercepted, not recovered.

## Next work

- `func_800898C4` and `func_80080D8C` (124 bytes each).
- Stale older suites from checkpoint 347 remain to be re-run.
