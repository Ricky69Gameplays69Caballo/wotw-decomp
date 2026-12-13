# Whole-game checkpoint 326 — func_800C16DC whole routine

Date: 2026-10-19  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Change

Added the complete 88-byte routine `func_800C16DC` to `research/whole_routine_candidates.cpp`. When the small-data word at `0x80259730` is nonzero, it calls `func_800C03A8(0x800F9320)`, then returns the word at `+8` of its argument (0 when the argument is null). Otherwise it returns 0.

## Verification

`tools/verify_whole_routine_func_800c16dc.py` passes **256 pristine-DOL comparisons**. The verifier covers the flag values 0, 1, `0xFFFFFFFF`, and random, with null and non-null arguments and random object bytes. It compares the return value, the callee's recorded argument, and the object block in full. The callee call site and the small-data offset are decoded from the DOL and asserted, and `r13` is aligned so the original reads `0x80259730`.

Report: `build/research/whole-routine-func-800c16dc-verification.json`

The candidate uses the absolute small-data address. As with the earlier small-data routines, the running game must keep `r13` at the value the verifier uses.

## Build and inventory

- Inventory: **1,499 / 2,385 routines verified** (was 1,498), 298,184 verified bytes (**36.00% of game code**), 531 assembly fallbacks (461,936 bytes).
- Original-source build succeeds. Kitchen render verification passes 1,536 cases. 13-input reconciliation passes.
- All ten whole routines in `whole_routine_candidates.cpp` were re-verified after the shared file changed.

## Limits

- The build is relocatable and **not a matching DOL**. No boot or gameplay validation was performed.
- `func_800C03A8` is intercepted, not recovered.
- The assignment is still in progress.

## Deferred or skipped

- `func_800C9F28`: reads hardware registers at `0xCC00206E` and `0x800000CC`, which the harness does not map.
- `func_800CB8E4`: calls DSP and AI routines (`DSPCancelTask`, `OSSleepThread`, `AIStopDMA`) and needs their interfaces before it can be verified.
- `func_8007EDB8` (`r12` return), `func_800ABFD0` (MMIO), `func_800C9198` (`OSPanic`), `func_800B6178` (varargs), `func_8008BCB0` (MMIO at `0xCC002000`), `func_800BAAA4` (stack arguments).
