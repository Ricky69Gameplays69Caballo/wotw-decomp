# Whole-game checkpoint 330 — func_800CD99C whole routine

Date: 2026-10-19  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Change

Added the complete 108-byte routine `func_800CD99C` to `research/whole_routine_candidates.cpp`. With interrupts disabled, it clears the byte at `object+0x13C`, calls `func_800CD048` with the object pointer and the floats at `+0x140`, `+0x148`, `+0x144`, `+0x14C`, and `+0x150` (in `f1`–`f5`), restores the interrupt state, and returns the callee's integer.

## Verification

`tools/verify_whole_routine_func_800cd99c.py` passes **448 pristine-DOL comparisons**. `func_800CD048` is intercepted. The verifier records the object pointer and the five floats (as single-precision bit patterns) on each call, and compares them with the candidate. It also compares the callee's controlled return value, the interrupt sequence, and the full 0x200-byte object block. The callee call site is decoded from the DOL and asserted.

Report: `build/research/whole-routine-func-800cd99c-verification.json`

## Build and inventory

- Inventory: **1,504 / 2,385 routines verified** (was 1,503), 298,676 verified bytes (**36.06% of game code**), 526 assembly fallbacks (461,444 bytes).
- Original-source build succeeds. Kitchen render verification passes 1,536 cases. 13-input reconciliation passes.
- All whole routines in the shared candidate file were re-verified.

## Limits

- The build is relocatable and **not a matching DOL**. No boot or gameplay validation was performed.
- `func_800CD048`, `OSDisableInterrupts`, and `OSRestoreInterrupts` are intercepted, not recovered.
- The assignment is still in progress.

## Next work

- Small leaves: `func_800BBFE0` (96), `func_800C5A8C` (96).
- Deferred: `func_8007EDB8` (`r12` return), `func_800ABFD0` (MMIO), `func_800C9198` (`OSPanic`), `func_800B6178` (varargs), `func_8008BCB0` (MMIO), `func_800BAAA4` (stack arguments), `func_800C9F28` (MMIO), `func_800CB8E4` (DSP/AI), `func_800BF25C` (needs `func_800BF4C4`).
