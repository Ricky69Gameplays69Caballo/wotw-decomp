# Whole-game checkpoint 342 — func_800BF39C whole routine, func_800ABDEC cases extended

Date: 2026-10-19  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Change

- Added the complete 112-byte routine `func_800BF39C`. With a zero argument it returns 1 when the small-data word at `0x80259704` is zero, else 0. With a nonzero argument it loops while that word is nonzero: when the word at `0x80254B48` is nonzero and `func_800C27AC` returns nonzero, it calls `func_800BF340`; then it calls `func_800C0368`. The loop returns 1.
- Extended the `func_800ABDEC` case set from 5 to 168 cases (values 0, 1, 0x40, 0x80000000, all-ones, and 128 random values with eight repeats each).

## Verification

- `tools/verify_whole_routine_func_800bf39c.py` passes **120 pristine-DOL comparisons**: arguments 0, 1, and all-ones; initial word values 0, 1, 2, 4, and 7; both flag values; and random scripted returns for `func_800C27AC`. `func_800C0368` is intercepted and decrements the word, which lets every loop terminate. Each case compares the return value, the ordered event sequence, and the final word. The small-data offset is decoded from the DOL and aligned through `r13`.
- `tools/verify_whole_routine_func_800ad25c.py` now passes **189 pristine-DOL comparisons** (21 for `func_800AD25C`, 168 for `func_800ABDEC`).

Reports: `build/research/whole-routine-func-800bf39c-verification.json`, `build/research/whole-routine-func-800ad25c-verification.json`.

## Build and inventory

- Inventory: **1,519 / 2,385 routines verified** (was 1,518), 300,152 verified bytes (**36.25% of game code**), 511 assembly fallbacks (459,968 bytes).
- Original-source build succeeds. Kitchen render verification passes 1,536 cases. 13-input reconciliation passes.
- All twenty-six whole routines in the shared candidate file were re-verified.

## Limits

- The build is relocatable and **not a matching DOL**. No boot or gameplay validation was performed.
- `func_800C0368`, `func_800C27AC`, and `func_800BF340` are intercepted, not recovered. The verifier's model of `func_800C0368` (decrementing the word) is a stand-in, so the loop's termination is a property of that model, not of the real callee.
- The assignment is still in progress.

## Next work

- Re-list the smallest remaining fallbacks (the 112-byte group: `func_80080824`, `func_8007FC4C`, `func_800C21D4`, `func_8008E980`, `func_800C29DC`, `func_8008BC40`).
- Still deferred: `func_8007EDB8` (`r12` return), `func_800ABFD0` (MMIO), `func_800C9198` (`OSPanic`), `func_800B6178` (varargs), `func_8008BCB0` (MMIO), `func_800BAAA4` (stack arguments), `func_800C9F28` (MMIO), `func_800CB8E4` (DSP/AI), `func_800BF25C` (needs `func_800BF4C4`).
