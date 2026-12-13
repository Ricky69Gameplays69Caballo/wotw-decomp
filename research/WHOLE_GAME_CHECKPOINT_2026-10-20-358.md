# Whole-game checkpoint 358 — func_80080D8C conditional reset and handler install

Date: 2026-10-20  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Change

Added the complete 124-byte routine `func_80080D8C` to `research/whole_routine_candidates.cpp`. When the word at `0x80183D00` equals `0xFFFF8000`, it resets `0x801ED400`, `0x801ED404` (to `-1`), `0x801ED40C` and `0x801ED3C0` to zero, sets the bytes at `0x801ED410` and `0x801ED411` to 1, calls `func_800808B4` (`0x800808B4`), and installs the exception handler `0x80080A44` for vector 2 through `__OSSetExceptionHandler` (`0x80088E08`).

## Verification

`tools/verify_whole_routine_func_80080d8c.py` passes **96 pristine-DOL comparisons**: about 60% with the status word at `0xFFFF8000` and the rest with other values (including near-miss values). `func_800808B4` and `__OSSetExceptionHandler` are intercepted; the handler call's vector and handler arguments are compared. The status word and the 96-byte reset block at `0x801ED3C0` are compared in full, including the skipped path. Both call targets are decoded from the DOL and asserted.

Report: `build/research/whole-routine-func-80080d8c-verification.json`

## Build and inventory

- All 39 whole-routine verifiers pass against the changed candidate file.
- Run order: build, Kitchen render, inventory, reconciliation. Inventory: **1,535 / 2,385 routines verified**, 302,012 verified bytes (**36.49% of game code**), 495 assembly fallbacks (458,108 bytes).
- Kitchen render verification passes 1,536 cases; 13-input reconciliation passes at 36.49%.
- Pristine DOL SHA-1 re-checked: unchanged.

## Limits

- The build is relocatable and **not a matching DOL**. No boot or gameplay validation was performed.
- `func_800808B4` and `__OSSetExceptionHandler` are intercepted, not recovered. The exception handler at `0x80080A44` is referenced by address only.

## Next work

- The 124-byte undeferred group is complete. Remaining fallbacks are deferred (r12 return, varargs, MMIO, stack arguments, DSP) or larger.
- Stale older suites from checkpoint 347 remain to be re-run.
