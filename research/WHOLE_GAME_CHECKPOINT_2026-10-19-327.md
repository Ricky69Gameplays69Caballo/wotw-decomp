# Whole-game checkpoint 327 — func_800C27AC and func_800BB988 whole routines

Date: 2026-10-19  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Change

- `func_800C27AC` (92 bytes): returns 0 when the small-data word at `0x80259730` is zero. Otherwise it calls `func_800C03A8(0x800F94F4)`, then returns 1 and clears the small-data word at `0x80259780` when that word is nonzero, or returns 0 when it is zero.
- `func_800BB988` (92 bytes): when the word at `0x80189BC0` is nonzero, it calls `func_800BCF18`. If the word at `0x801F81C4` is not `0x12345678`, it reports the message at `0x800F85EC` and halts.

## Verification

`tools/verify_whole_routine_func_800c27ac.py` passes **60 pristine-DOL comparisons**: 48 for `func_800C27AC` and 12 for `func_800BB988`.

- For `func_800C27AC`, the verifier covers both small-data words over zero, one, all-ones, and random values, with the callee's write to the second word also controlled. It compares the return value, the callee's argument, the final words, and the event sequence. The small-data offsets are decoded from the DOL, checked for consistency (they differ by 80, the distance between the two addresses), and used to align `r13`.
- For `func_800BB988`, the verifier covers the flag and the compare word, including the exact `0x12345678` value and near misses. `OSReport` and `PPCHalt` are intercepted; the real halt is not executed.

Report: `build/research/whole-routine-func-800c27ac-verification.json` (both names, suite `whole_routine`).

## Build and inventory

- Inventory: **1,501 / 2,385 routines verified** (was 1,499), 298,368 verified bytes (**36.02% of game code**), 529 assembly fallbacks (461,752 bytes).
- Original-source build succeeds. Kitchen render verification passes 1,536 cases. 13-input reconciliation passes.
- All eleven whole routines in `whole_routine_candidates.cpp` were re-verified after the shared file changed.

## Limits

- The build is relocatable and **not a matching DOL**. No boot or gameplay validation was performed.
- `func_800C03A8`, `func_800BCF18`, `OSReport`, and `PPCHalt` are intercepted, not recovered.
- The `r13` alignment for `func_800C27AC` is an assumption that the running game must satisfy, as in the earlier small-data routines.
- The assignment is still in progress.

## Next work

- `func_800BF25C` (92 bytes) calls `func_800BF4C4` and needs its interface; deferred.
- Still deferred: `func_800C9F28` (MMIO), `func_800CB8E4` (DSP/AI), `func_8007EDB8` (`r12` return), `func_800ABFD0` (MMIO), `func_800C9198` (`OSPanic`), `func_800B6178` (varargs), `func_8008BCB0` (MMIO), `func_800BAAA4` (stack arguments).
