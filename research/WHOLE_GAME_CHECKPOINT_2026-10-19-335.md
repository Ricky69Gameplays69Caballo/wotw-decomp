# Whole-game checkpoint 335 — func_8007FBFC whole routine

Date: 2026-10-19  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Change

Added the complete 80-byte routine `func_8007FBFC` to `research/whole_routine_candidates.cpp`. It calls `func_8007FAB4`, polls `func_8007FB1C` until it returns nonzero, then loops (`func_8007FAE0`, then `func_8007FB1C`) while the status is 0xFF, calls `func_8007FAE0` once more, and calls `func_8007FB5C(2)`.

## Verification

`tools/verify_whole_routine_func_8007fbfc.py` passes **96 pristine-DOL comparisons**. Each case is a scripted status sequence: some zeros, then a nonzero value, then some 0xFF values, then a final value. All four device routines are intercepted at their call boundaries. The verifier compares the complete ordered event sequence (init, status returns, the second and third calls, and the argument) in the DOL and the candidate. Each script must be fully consumed in both executions. Every call site is decoded from the DOL and asserted.

Report: `build/research/whole-routine-func-8007fbfc-verification.json`

The routine's correctness depends on the device returning values that end the loops. The verifier checks control flow against scripted returns, not against real hardware behavior.

## Build and inventory

- Inventory: **1,510 / 2,385 routines verified** (was 1,509), 299,224 verified bytes (**36.13% of game code**), 520 assembly fallbacks (460,896 bytes).
- Original-source build succeeds. Kitchen render verification passes 1,536 cases. 13-input reconciliation passes.
- All seventeen whole routines in the shared candidate file were re-verified.

## Limits

- The build is relocatable and **not a matching DOL**. No boot or gameplay validation was performed.
- The four device routines are intercepted, not recovered.
- The assignment is still in progress.

## Next work

- `func_800A3AD8` (100 bytes) in `asm/text_0x8009aa4c.s`.
- Still deferred: `func_8007EDB8` (`r12` return), `func_800ABFD0` (MMIO), `func_800C9198` (`OSPanic`), `func_800B6178` (varargs), `func_8008BCB0` (MMIO), `func_800BAAA4` (stack arguments), `func_800C9F28` (MMIO), `func_800CB8E4` (DSP/AI), `func_800BF25C` (needs `func_800BF4C4`).
