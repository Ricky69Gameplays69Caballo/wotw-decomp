# Whole-game checkpoint 329 — func_800CCF84 whole routine

Date: 2026-10-19  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Change

Added the complete 108-byte routine `func_800CCF84` to `research/whole_routine_candidates.cpp`. With interrupts disabled, it copies three halfwords from a source pointer to `object+0x1EC`, `+0x1EE`, and `+0x1F0`, sets bit `0x100000` in the word at `object+0x1C`, and restores the interrupt state.

## Verification

`tools/verify_whole_routine_func_800cca.py` now covers four routines and passes **1,136 pristine-DOL comparisons**. For `func_800CCF84`, the second argument is a pointer to a mapped source buffer that the verifier fills per case. Each run compares the full object block, the interrupt event sequence, and the return from `OSRestoreInterrupts` against the `OSDisableInterrupts` value.

Report: `build/research/whole-routine-func-800cca-verification.json` (all four names, suite `whole_routine`).

## Build and inventory

- Inventory: **1,503 / 2,385 routines verified** (was 1,502), 298,568 verified bytes (**36.05% of game code**), 527 assembly fallbacks (461,552 bytes).
- Original-source build succeeds. Kitchen render verification passes 1,536 cases. 13-input reconciliation passes.
- All whole routines in the shared candidate file were re-verified.

## Limits

- The build is relocatable and **not a matching DOL**. No boot or gameplay validation was performed.
- `OSDisableInterrupts` and `OSRestoreInterrupts` are intercepted, not recovered.
- The assignment is still in progress.

## Next work

- Small leaves: `func_800CD99C` (108), `func_800BBFE0` (96), `func_800C5A8C` (96).
- Deferred: `func_8007EDB8` (`r12` return), `func_800ABFD0` (MMIO), `func_800C9198` (`OSPanic`), `func_800B6178` (varargs), `func_8008BCB0` (MMIO), `func_800BAAA4` (stack arguments), `func_800C9F28` (MMIO), `func_800CB8E4` (DSP/AI), `func_800BF25C` (needs `func_800BF4C4`).
