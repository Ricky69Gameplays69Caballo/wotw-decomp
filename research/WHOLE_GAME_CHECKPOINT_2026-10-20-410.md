# Whole-game checkpoint 410 — func_800ABED8 flag clear; func_80082334 round-toward-zero

Date: 2026-10-20  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Selection

`func_800AE6F4` (176 bytes) is a stack-local iterator that depends on two verified callees and `memcpy`; it needs scripted writes into the stack record and was left for a later step. `func_800ABED8` (184 bytes) and `func_80082334` (200 bytes) have shallow callees or none, so they were taken.

## Changes

1. **`func_800ABED8()`** (184 bytes) to `research/whole_routine_candidates.cpp`. With interrupts disabled (`OSDisableInterrupts` 0x8008B060), it reads the block at the word `0x802596A8` and tests bit `0x4` of its `+0xC` word. If the bit is clear, it restores interrupts and returns 0. If set, it clears the bit, masks the MMIO word at `0xCC006828` with 0x405, restores interrupts (`OSRestoreInterrupts` 0x8008B088) and returns 1.
2. **`func_80082334(argument1)`** (200 bytes) to `research/whole_routine_candidates.cpp`. A single-precision round-toward-zero helper on the float bits: exponent above 22 returns the argument (or doubles it for inf/NaN); exponents 0 to 22 truncate the fraction when `argument + 1e30f > 0`; exponents below 0 return -1.0 for negative values, +0.0 otherwise, or the argument when `argument + 1e30f` is not positive. The constants are 1e30f (0x80259490) and 0.0f (0x80259494), read from the DOL.

## Verification

- `tools/verify_whole_routine_func_800abed8.py` passes **96 pristine-DOL comparisons** (46 returned 0, 50 returned 1). The three bl sites are decoded and asserted (0x800ABEE4, 0x800ABEFC, 0x800ABF28). `OSDisableInterrupts` and `OSRestoreInterrupts` are intercepted, and the restore argument is recorded. The MMIO page 0xCC000000 is mapped as plain memory.
- `tools/verify_whole_routine_func_80082334.py` passes **96 pristine-DOL comparisons** over single-precision inputs: zero, negative zero, infinities, NaNs, subnormals, exponents 100 to 159, values near 1 and 2^23, and random bit patterns. The result in f1 is compared as its raw 64-bit register value, so the comparison is exact.

Reports: `build/research/whole-routine-func-800abed8-verification.json`, `build/research/whole-routine-func-80082334-verification.json`

## Build and inventory

- All 86 whole-routine verifiers pass against the changed candidate file.
- Run order: build, Kitchen render, inventory, reconciliation. Inventory: **1,582 / 2,385 routines verified**, 308,540 verified bytes (**37.34% of game code**), 448 assembly fallbacks (451,580 bytes).
- Kitchen render verification passes 1,536 cases; 13-input reconciliation passes at 37.34%.

## Limits

- The build is relocatable and **not a matching DOL**. No boot or gameplay validation was performed.
- `OSDisableInterrupts` and `OSRestoreInterrupts` are intercepted, not recovered; the MMIO word is plain memory.
