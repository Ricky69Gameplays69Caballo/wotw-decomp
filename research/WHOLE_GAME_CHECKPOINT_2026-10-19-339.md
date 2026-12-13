# Whole-game checkpoint 339 — func_800CCBD0 whole routine

Date: 2026-10-19  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Change

Added the complete 100-byte routine `func_800CCBD0` to `research/whole_routine_candidates.cpp`. With interrupts disabled, it stores halfword 1 at `object+0x16E`, zero halfwords at `+0x17A`, `+0x178`, `+0x176` and `+0x174`, clears bit `0x40` and sets bit `0x20` in the word at `object+0x1C`, then restores the interrupt state.

## Verification

It is covered by `tools/verify_whole_routine_func_800cca.py`, which now includes six routines and passes **1,704 pristine-DOL comparisons**. Each run compares the full 0x200-byte object block and the interrupt event sequence, with `OSRestoreInterrupts` checked against the `OSDisableInterrupts` return.

Report: `build/research/whole-routine-func-800cca-verification.json` (all six names, suite `whole_routine`).

## Build and inventory

- Inventory: **1,515 / 2,385 routines verified** (was 1,514), 299,724 verified bytes (**36.20% of game code**), 515 assembly fallbacks (460,396 bytes).
- Original-source build succeeds. Kitchen render verification passes 1,536 cases. 13-input reconciliation passes.
- All twenty-two whole routines in the shared candidate file were re-verified.

## Limits

- The build is relocatable and **not a matching DOL**. No boot or gameplay validation was performed.
- `OSDisableInterrupts` and `OSRestoreInterrupts` are intercepted, not recovered.
- The assignment is still in progress.

## Next work

- Re-list the smallest remaining fallbacks and continue.
- Still deferred: `func_8007EDB8` (`r12` return), `func_800ABFD0` (MMIO), `func_800C9198` (`OSPanic`), `func_800B6178` (varargs), `func_8008BCB0` (MMIO), `func_800BAAA4` (stack arguments), `func_800C9F28` (MMIO), `func_800CB8E4` (DSP/AI), `func_800BF25C` (needs `func_800BF4C4`).
