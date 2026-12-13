# Whole-game checkpoint 344 — func_800C29DC whole routine

Date: 2026-10-19  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Change

Added the complete 88-byte routine `func_800C29DC` to `research/whole_routine_candidates.cpp`. It copies its source string into the buffer at `0x80204B60` with the SDK `strcpy` (0x80082AD4), then stores the second, third, and fourth arguments and the constant 1 to the small-data words `0x8025978C`, `0x8025976C`, `0x80259D84`, and `0x80259770`.

## Verification

`tools/verify_whole_routine_func_800c29dc.py` passes **15 pristine-DOL comparisons**: source strings of length 0, 1, 7, 31, and 62, three each. `strcpy` runs from the DOL in both executions and is not intercepted. The verifier checks that the four small-data stores share one `r13` base, which is required for the candidate's absolute addresses to be correct, and it asserts the `strcpy` call target. Each run compares the 0x80-byte buffer and the four words.

Report: `build/research/whole-routine-func-800c29dc-verification.json`

## Build and inventory

- Inventory: **1,521 / 2,385 routines verified** (was 1,520), 300,376 verified bytes (**36.28% of game code**), 509 assembly fallbacks (459,744 bytes).
- Original-source build succeeds. Kitchen render verification passes 1,536 cases. 13-input reconciliation passes.
- All twenty-eight whole routines in the shared candidate file were re-verified.

## Limits

- The build is relocatable and **not a matching DOL**. No boot or gameplay validation was performed.
- The `strcpy` SDK routine is executed from the DOL, not recovered.
- The assignment is still in progress.

## Next work

- Remaining 112-byte group: `func_80080824`, `func_8007FC4C`, `func_8008E980`. `func_8008BC40` is in the OS range.
- Still deferred: `func_8007EDB8` (`r12` return), `func_800ABFD0` (MMIO), `func_800C9198` (`OSPanic`), `func_800B6178` (varargs), `func_8008BCB0` (MMIO), `func_800BAAA4` (stack arguments), `func_800C9F28` (MMIO), `func_800CB8E4` (DSP/AI), `func_800BF25C` (needs `func_800BF4C4`).
