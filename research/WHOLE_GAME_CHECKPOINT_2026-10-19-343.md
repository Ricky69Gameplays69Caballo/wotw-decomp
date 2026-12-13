# Whole-game checkpoint 343 — func_800C21D4 whole routine

Date: 2026-10-19  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Change

Added the complete 112-byte routine `func_800C21D4` to `research/whole_routine_candidates.cpp`. It makes two calls to `func_800CCF84`. Each call passes the object pointer read through the pointer chain at `0x80204970+0xB4` (or `+0xB8`), offset +4, and a stack record of three halfwords: a byte from `+0xC4` (or `+0xC8`), then zeros.

## Verification

`tools/verify_whole_routine_func_800c21d4.py` passes **20 pristine-DOL comparisons**. Sixteen byte combinations of the two source bytes are each run with a random seed. `func_800CCF84` is intercepted at its entry; the verifier records its object pointer and the three halfwords it reads from the record, in order. The 0x100-byte global block is compared. The call sites are decoded from the DOL and asserted.

Report: `build/research/whole-routine-func-800c21d4-verification.json`

## Build and inventory

- Inventory: **1,520 / 2,385 routines verified** (was 1,519), 300,264 verified bytes (**36.27% of game code**), 510 assembly fallbacks (459,856 bytes).
- Original-source build succeeds. Kitchen render verification passes 1,536 cases. 13-input reconciliation passes.
- All twenty-seven whole routines in the shared candidate file were re-verified.

## Limits

- The build is relocatable and **not a matching DOL**. No boot or gameplay validation was performed.
- `func_800CCF84` is intercepted here (it is recovered and verified separately).
- The assignment is still in progress.

## Next work

- Remaining 112-byte group: `func_80080824`, `func_8007FC4C`, `func_8008E980`, `func_800C29DC`. `func_8008BC40` is in the OS range and not yet read.
- Still deferred: `func_8007EDB8` (`r12` return), `func_800ABFD0` (MMIO), `func_800C9198` (`OSPanic`), `func_800B6178` (varargs), `func_8008BCB0` (MMIO), `func_800BAAA4` (stack arguments), `func_800C9F28` (MMIO), `func_800CB8E4` (DSP/AI), `func_800BF25C` (needs `func_800BF4C4`).
