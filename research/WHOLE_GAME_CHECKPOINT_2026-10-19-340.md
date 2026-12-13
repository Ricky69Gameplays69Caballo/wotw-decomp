# Whole-game checkpoint 340 — func_800B5B04 whole routine

Date: 2026-10-19  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Change

Added the complete 80-byte routine `func_800B5B04` to `research/whole_routine_candidates.cpp`. When the counter at `0x80188734` is below the count at `0x801888D0`, it zeroes the halfword at `+4` of the entry `base + counter * 0xF8` (base from `0x80188738`), stores `counter + 1`, and returns the entry. Otherwise it calls `func_800B9E08(0x13)` and returns the base pointer.

## Verification

`tools/verify_whole_routine_func_800b5b04.py` passes **90 pristine-DOL comparisons**. Counters 0, 1, 2, 3, and 5 cross count values 0 through 5, each with three random arena images. The report path (`func_800B9E08`, intercepted) records its argument. The verifier compares the returned pointer, the event sequence, the updated counter, and the 0x800-byte arena. The callee call site is decoded from the DOL and asserted.

Report: `build/research/whole-routine-func-800b5b04-verification.json`

## Build and inventory

- Inventory: **1,516 / 2,385 routines verified** (was 1,515), 299,828 verified bytes (**36.21% of game code**), 514 assembly fallbacks (460,292 bytes).
- Original-source build succeeds. Kitchen render verification passes 1,536 cases. 13-input reconciliation passes.
- All twenty-three whole routines in the shared candidate file were re-verified.

## Limits

- The build is relocatable and **not a matching DOL**. No boot or gameplay validation was performed.
- `func_800B9E08` is intercepted, not recovered.
- The assignment is still in progress.

## Next work

- Re-list the smallest remaining fallbacks and continue.
- Still deferred: `func_8007EDB8` (`r12` return), `func_800ABFD0` (MMIO), `func_800C9198` (`OSPanic`), `func_800B6178` (varargs), `func_8008BCB0` (MMIO), `func_800BAAA4` (stack arguments), `func_800C9F28` (MMIO), `func_800CB8E4` (DSP/AI), `func_800BF25C` (needs `func_800BF4C4`).
