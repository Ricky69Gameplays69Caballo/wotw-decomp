# Whole-game checkpoint 332 — func_800C5A8C whole routine

Date: 2026-10-19  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Change

Added the complete 96-byte routine `func_800C5A8C` to `research/whole_routine_candidates.cpp`. When the object pointer is non-null, it converts the signed argument to float, multiplies by the DOL constant at `0x800F9A40`, truncates toward zero with `fctiwz` semantics (out-of-range values and NaN give `0x80000000`), shifts the result left 16, and stores it to `object+0x5C`. A null object pointer skips the store.

## Verification

`tools/verify_whole_routine_func_800c5a8c.py` passes **534 pristine-DOL comparisons** over a null and a non-null object, for edge arguments (0, 1, -1, `0x7FFFFFFF`, `0x80000000`, `0x00010000`, `0xFFFF0000`, 12345, and random values) plus 512 random cases. Each run compares the 32-byte object block. The scale constant is read from the DOL.

Report: `build/research/whole-routine-func-800c5a8c-verification.json`

## Build and inventory

- Inventory: **1,506 / 2,385 routines verified** (was 1,505), 298,868 verified bytes (**36.08% of game code**), 524 assembly fallbacks (461,252 bytes).
- Original-source build succeeds. Kitchen render verification passes 1,536 cases. 13-input reconciliation passes.
- All whole routines in the shared candidate file were re-verified.

## Limits

- The build is relocatable and **not a matching DOL**. No boot or gameplay validation was performed.
- The assignment is still in progress.

## Next work

- Deferred: `func_8007EDB8` (`r12` return), `func_800ABFD0` (MMIO), `func_800C9198` (`OSPanic`), `func_800B6178` (varargs), `func_8008BCB0` (MMIO), `func_800BAAA4` (stack arguments), `func_800C9F28` (MMIO), `func_800CB8E4` (DSP/AI), `func_800BF25C` (needs `func_800BF4C4`).
- Next small leaves: pick from the next-smallest fallbacks (list them again with the size query), e.g. `func_800AE1CC`, `func_800B28F4`, `func_800BFA78`-style leaves not yet done.
