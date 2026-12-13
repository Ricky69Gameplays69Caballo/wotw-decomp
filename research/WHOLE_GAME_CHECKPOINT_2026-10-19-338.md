# Whole-game checkpoint 338 — func_800AE1CC whole routine

Date: 2026-10-19  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Change

Added the complete 100-byte routine `func_800AE1CC` to `research/whole_routine_candidates.cpp`. When the object's word 0 is nonzero, it computes `diff = word[3] - word[0]`. If `diff > 0x80` (unsigned) it calls `func_800C6FC8(word[0], diff)`; otherwise it calls `func_800ACF24(word[0], diff)`. When flags bit 0 is set, it also calls `func_800C6FC8(object)`.

## Verification

`tools/verify_whole_routine_func_800ae1cc.py` passes **84 pristine-DOL comparisons**. Object word 0 is zero, one, or random, with word 3 at several offsets around the `0x80` threshold and at wraparound. Flags cover 0 through 3. The two call shapes of `func_800C6FC8` are told apart by their first argument (the field value versus the object pointer). Each run compares the ordered call events, including both arguments of `func_800ACF24`, and the 32-byte object block. All three call sites are decoded from the DOL and asserted.

Report: `build/research/whole-routine-func-800ae1cc-verification.json`

## Build and inventory

- Inventory: **1,514 / 2,385 routines verified** (was 1,513), 299,624 verified bytes (**36.18% of game code**), 516 assembly fallbacks (460,496 bytes).
- Original-source build succeeds. Kitchen render verification passes 1,536 cases. 13-input reconciliation passes.
- All twenty-one whole routines in the shared candidate file were re-verified.

## Limits

- The build is relocatable and **not a matching DOL**. No boot or gameplay validation was performed.
- `func_800C6FC8` and `func_800ACF24` are intercepted, not recovered.
- The assignment is still in progress.

## Next work

- Re-list the smallest remaining fallbacks and continue.
- Still deferred: `func_8007EDB8` (`r12` return), `func_800ABFD0` (MMIO), `func_800C9198` (`OSPanic`), `func_800B6178` (varargs), `func_8008BCB0` (MMIO), `func_800BAAA4` (stack arguments), `func_800C9F28` (MMIO), `func_800CB8E4` (DSP/AI), `func_800BF25C` (needs `func_800BF4C4`).
