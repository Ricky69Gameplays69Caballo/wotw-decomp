# Whole-game checkpoint 341 — func_800AD25C and func_800ABDEC whole routines

Date: 2026-10-19  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Change

- `func_800AD25C` (104 bytes): when the size argument is nonzero, takes `base = size > 0x80 (unsigned) ? func_800C6F38(size) : func_800AD198(size)`, stores `base` at object+0 and +4 and `base + size` at object+0xC. When the size is zero, calls `func_800AD234(object)`.
- `func_800ABDEC` (108 bytes): with interrupts disabled, unmasks interrupt bit `0x40` when the argument is nonzero and masks it otherwise. It swaps the argument into the word that the pointer at small-data word `0x802596A8` addresses, returns the previous value, and restores interrupts.

## Verification

`tools/verify_whole_routine_func_800ad25c.py` passes **26 pristine-DOL comparisons**: 21 for `func_800AD25C` (sizes 0, 1, 0x7F, 0x80, 0x81, 0x200, 0xFFFFFFFF with three return values) and 5 for `func_800ABDEC`.

Both routines' callees are intercepted at their entry addresses, with their call sites decoded from the DOL and asserted. Only the arguments each callee takes are recorded. The disable call returns a fixed interrupt state so both executions agree. The small-data slot is aligned through `r13`. Each run compares the ordered event sequence, the object block, the return value, and the slot's target word.

`func_800ABDEC` has few cases (five). The value set covers zero, one, `0x40`, all-ones, and random, but its coverage is thin. It is a candidate for extension.

Report: `build/research/whole-routine-func-800ad25c-verification.json` (both names, suite `whole_routine`).

## Build and inventory

- Inventory: **1,518 / 2,385 routines verified** (was 1,516), 300,040 verified bytes (**36.24% of game code**), 512 assembly fallbacks (460,080 bytes).
- Original-source build succeeds. Kitchen render verification passes 1,536 cases. 13-input reconciliation passes.
- All twenty-five whole routines in the shared candidate file were re-verified.

## Process note

During this step I accidentally created a placeholder file and folder at `C:\Users\USER\Decomp\placeholder`, outside the project. I removed both (verified empty before deletion). Nothing else was affected. The mistaken calls were reads or failed edits, which created nothing else.

## Limits

- The build is relocatable and **not a matching DOL**. No boot or gameplay validation was performed.
- The callees (`func_800C6F38`, `func_800AD198`, `func_800AD234`, and the interrupt primitives) are intercepted, not recovered.
- The assignment is still in progress.

## Next work

- Extend `func_800ABDEC`'s case set.
- Re-list the smallest remaining fallbacks and continue.
- Still deferred: `func_8007EDB8` (`r12` return), `func_800ABFD0` (MMIO), `func_800C9198` (`OSPanic`), `func_800B6178` (varargs), `func_8008BCB0` (MMIO), `func_800BAAA4` (stack arguments), `func_800C9F28` (MMIO), `func_800CB8E4` (DSP/AI), `func_800BF25C` (needs `func_800BF4C4`).
