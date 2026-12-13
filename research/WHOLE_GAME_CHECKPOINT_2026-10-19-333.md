# Whole-game checkpoint 333 — func_800CCC34 and func_800BF340 whole routines

Date: 2026-10-19  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Change

- `func_800CCC34` (92 bytes): with interrupts disabled, stores the low halfwords of its two arguments to `object+0x178` and `object+0x17A`, sets bit `0x40` in the word at `object+0x1C`, and restores the interrupt state.
- `func_800BF340` (92 bytes): reads the small-data count at `0x80259700`. When it is zero, clears the word at `0x80259704`. Otherwise it looks up the table entry at `0x80255078 + 0x304 + (count - 1) * 0x338`; a null entry calls `func_800BF728`, and a nonnull entry calls `func_800BD340`.

## Verification

- `tools/verify_whole_routine_func_800cca.py` now covers five routines and passes **1,420 pristine-DOL comparisons** in total. For `func_800CCC34`, the verifier also supplies `r5` (the second argument) and compares the full object block and the interrupt sequence.
- `tools/verify_whole_routine_func_800bf340.py` passes **82 pristine-DOL comparisons** over counts 0, 1, 2, 3, 5, and random values, with null, nonnull, and random table entries. Both callees are intercepted, and the event sequence and the cleared word are compared. The small-data offset is decoded from the DOL and used to align `r13`.

Reports: `build/research/whole-routine-func-800cca-verification.json` (now including `func_800CCC34`) and `build/research/whole-routine-func-800bf340-verification.json`.

## Build and inventory

- Inventory: **1,508 / 2,385 routines verified** (was 1,506), 299,052 verified bytes (**36.11% of game code**), 522 assembly fallbacks (461,068 bytes).
- Original-source build succeeds. Kitchen render verification passes 1,536 cases. 13-input reconciliation passes.
- All whole routines in the shared candidate file were re-verified.

## Limits

- The build is relocatable and **not a matching DOL**. No boot or gameplay validation was performed.
- The callees (`func_800BD340`, `func_800BF728`, and the interrupt routines) are intercepted, not recovered.
- The `r13` alignment for `func_800BF340` is an assumption the running game must satisfy, as for the other small-data routines.
- The assignment is still in progress.

## Next work

- Still deferred: `func_8007EDB8` (`r12` return), `func_800ABFD0` (MMIO), `func_800C9198` (`OSPanic`), `func_800B6178` (varargs), `func_8008BCB0` (MMIO), `func_800BAAA4` (stack arguments), `func_800C9F28` (MMIO), `func_800CB8E4` (DSP/AI), `func_800BF25C` (needs `func_800BF4C4`).
- Other candidates from the size list: `func_800826D0` (92), `func_8007FBFC` (80), `func_800A3AD8` (100).
