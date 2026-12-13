# Whole-game checkpoint 336 — func_800A3AD8 whole routine

Date: 2026-10-19  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Change

Added the complete 100-byte routine `func_800A3AD8` to `research/whole_routine_candidates.cpp`. It forms the card-block address `0x801EF950 + index * 0x110`. A zero first word returns -3. Otherwise it stores `a7` at `block+0xD4`, `a5 >> 7` at `block+0xAC`, `a4` at `block+0xB0`, and `a6` at `block+0xB4`, then returns the result of `func_8009E0C4(index, 0x800A39FC)`.

## Verification

`tools/verify_whole_routine_func_800a3ad8.py` passes **96 pristine-DOL comparisons**. Indexes 0 through 3 are covered, with flag values 0, 1, and random; callee return values 0, 1, -3, and random; and random arguments. Each run compares the return value, the callee's recorded arguments, and the full 0x110-byte block. The table base is decoded from the `lis`/`addi` pair, and the callback address and the callee call site are decoded and asserted.

Report: `build/research/whole-routine-func-800a3ad8-verification.json`

## Build and inventory

- Inventory: **1,511 / 2,385 routines verified** (was 1,510), 299,324 verified bytes (**36.14% of game code**), 519 assembly fallbacks (460,796 bytes).
- Original-source build succeeds. Kitchen render verification passes 1,536 cases. 13-input reconciliation passes.
- All eighteen whole routines in the shared candidate file were re-verified.

## Limits

- The build is relocatable and **not a matching DOL**. No boot or gameplay validation was performed.
- `func_8009E0C4` is intercepted, not recovered.
- The assignment is still in progress.

## Next work

- Still deferred: `func_8007EDB8` (`r12` return), `func_800ABFD0` (MMIO), `func_800C9198` (`OSPanic`), `func_800B6178` (varargs), `func_8008BCB0` (MMIO), `func_800BAAA4` (stack arguments), `func_800C9F28` (MMIO), `func_800CB8E4` (DSP/AI), `func_800BF25C` (needs `func_800BF4C4`).
- Re-list the smallest remaining fallbacks and continue.
