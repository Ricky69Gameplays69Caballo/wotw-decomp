# Whole-game checkpoint 398 — func_800CCEEC scaled float store under interrupts

Date: 2026-10-20  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Change

Added the complete 152-byte routine `func_800CCEEC(context, argument)` to `research/whole_routine_candidates.cpp`. With interrupts disabled (`OSDisableInterrupts` at 0x8008B060), it multiplies the float argument by the constant at 0x8025AD00 (65536.0f), converts it with `__cvt_fp2unsigned` (0x8007FF04), and clamps to 0x40000 when a second conversion of the same value exceeds 0x40000. It stores the high halfword of the result at `+0x1DE` and the low halfword at `+0x1E0`, sets 0x00080000 in the word at `+0x1C`, and restores interrupts (`OSRestoreInterrupts` at 0x8008B088).

## Verification

`tools/verify_whole_routine_func_800cceec.py` passes **96 pristine-DOL comparisons**. The arguments are random single-precision values from -3 to 12, passed in f1 as double bit patterns. The conversion results are scripted per case as pairs, so both sides of the 0x40000 clamp are exercised. The interrupt state is random. All four DOL call sites (0x800CCF10, 0x800CCF24, 0x800CCF30, 0x800CCF60) are decoded and asserted. The 0x200-byte context block and the ordered recorded calls are compared in full.

Report: `build/research/whole-routine-func-800cceec-verification.json`

## Build and inventory

- The verifier's file name was first mistyped and was renamed before the run; the report and source hash lines were corrected to match.
- All 73 whole-routine verifiers pass against the changed candidate file.
- Run order: build, Kitchen render, inventory, reconciliation. Inventory: **1,569 / 2,385 routines verified**, 306,396 verified bytes (**37.06% of game code**), 461 assembly fallbacks (453,724 bytes).
- Kitchen render verification passes 1,536 cases; 13-input reconciliation passes at 37.06%.

## Limits

- The build is relocatable and **not a matching DOL**. No boot or gameplay validation was performed.
- `OSDisableInterrupts`, `OSRestoreInterrupts` and `__cvt_fp2unsigned` are intercepted, not recovered. The conversion's own result for real inputs is scripted, not computed.
