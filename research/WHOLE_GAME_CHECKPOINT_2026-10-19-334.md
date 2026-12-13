# Whole-game checkpoint 334 — func_800826D0 whole routine

Date: 2026-10-19  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Change

Added the complete 92-byte routine `func_800826D0` to `research/whole_routine_candidates.cpp`. It builds a 24-byte local record {argument, uninitialized, 0x7FFFFFFF, halfword 0x0208, argument, 0x7FFFFFFF}, passes its address to `func_80083524` (0x80083524), then clears the byte at the pointer held in the record's first word.

The original also copies the small-data word at `0x802594CC` into a frame slot outside the record. That copy has no observable effect and is not modeled.

## Verification

`tools/verify_whole_routine_func_800826d0.py` passes **60 pristine-DOL comparisons**. Four arguments (including mapped addresses) and three target choices for the callee's rewrite are each run with four seeds. The callee (`func_80083524`, intercepted) records its record contents, skipping the uninitialized word at offset 4, and rewrites the first word to a controlled mapped target. The verifier compares the callee's view and the 32-byte object block. The small-data offset is decoded from the DOL and used to align `r13`.

Report: `build/research/whole-routine-func-800826d0-verification.json`

## Build and inventory

- Inventory: **1,509 / 2,385 routines verified** (was 1,508), 299,144 verified bytes (**36.12% of game code**), 521 assembly fallbacks (460,976 bytes).
- Original-source build succeeds. Kitchen render verification passes 1,536 cases. 13-input reconciliation passes.
- All sixteen whole routines in the shared candidate file were re-verified.

## Limits

- The build is relocatable and **not a matching DOL**. No boot or gameplay validation was performed.
- `func_80083524` is intercepted, not recovered.
- The assignment is still in progress.

## Next work

- Other candidates: `func_8007FBFC` (80 bytes), `func_800A3AD8` (100 bytes).
- Still deferred: `func_8007EDB8` (`r12` return), `func_800ABFD0` (MMIO), `func_800C9198` (`OSPanic`), `func_800B6178` (varargs), `func_8008BCB0` (MMIO), `func_800BAAA4` (stack arguments), `func_800C9F28` (MMIO), `func_800CB8E4` (DSP/AI), `func_800BF25C` (needs `func_800BF4C4`).
