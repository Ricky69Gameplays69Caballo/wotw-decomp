# Whole-game checkpoint 355 — func_800BF7DC state-selection routine

Date: 2026-10-20  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Change

Added the complete 120-byte routine `func_800BF7DC(argument)` to `research/whole_routine_candidates.cpp`. A zero argument calls `func_800BF4C4(0x800F8C50)`. A nonzero argument calls `0x800C10B0` when the word at `0x80254B40` is nonzero, and otherwise `0x800C10D0`, each with the word at `0x80254B64` and the address `0x80254940`; it then sets the word at `0x80254B48` to 1. Both branches finish with `func_800BF340`.

## Verification

`tools/verify_whole_routine_func_800bf7dc.py` passes **96 pristine-DOL comparisons** covering the zero and nonzero arguments and both `0x300` gate outcomes. All four callees are intercepted with ordered call comparison; `func_800BF4C4` records its one real argument, and the two-argument callees record both. The 1 KiB state block is compared in full. All four call targets are decoded from the DOL and asserted.

Two first-attempt errors were caught by the verifier and corrected: the `func_800BF4C4` call target was miscomputed (it decodes to `0x800BF4C4`), and the intercept recorded a scratch register as a second argument for a one-argument callee.

Report: `build/research/whole-routine-func-800bf7dc-verification.json`

## Build and inventory

- All 36 whole-routine verifiers pass against the changed candidate file.
- Run order: build, Kitchen render, inventory, reconciliation. Inventory: **1,532 / 2,385 routines verified**, 301,640 verified bytes (**36.44% of game code**), 498 assembly fallbacks (458,480 bytes).
- Kitchen render verification passes 1,536 cases; 13-input reconciliation passes at 36.44%.
- Pristine DOL SHA-1 re-checked: unchanged.

## Limits

- The build is relocatable and **not a matching DOL**. No boot or gameplay validation was performed.
- `func_800BF4C4`, `0x800C10B0`, `0x800C10D0` and `func_800BF340` are intercepted, not recovered.

## Next work

- Stale older suites from checkpoint 347 remain to be re-run.
- Remaining small fallbacks are mostly deferred (r12 return, varargs, MMIO, stack arguments, DSP). Next undeferred candidates are 124 bytes: `func_800B4048`, `func_800898C4`, `func_80080D8C`.
