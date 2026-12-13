# Whole-game checkpoint 413 — func_80080E08 mode-selected flag bytes

Date: 2026-10-20  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Selection

Re-ranked the remaining game-code fallbacks (SDK-prefixed names and the hard list excluded). The shallowest unblocked entry is `func_80080E08` (188 bytes): its two callees, `func_80080894` and `func_800808B4`, are already verified.

## Change

Added the complete 188-byte routine `func_80080E08(argument1)` to `research/whole_routine_candidates.cpp`. It returns 0 unless the word at `0x80183D00` is `0xFFFF8000`. Then, by argument1: 0 clears the byte at `0x801ED411`; 1 stores 1 there; 2 clears the byte at `0x801ED410` and calls `func_80080894`; 3 stores 1 at `0x801ED410` and calls `func_800808B4`. Modes 2 and 3 set the `0x80000000` bit of the result; other values change nothing. The result is `(byte 0x801ED410 << 8) | high | byte 0x801ED411`.

## Verification

`tools/verify_whole_routine_func_80080e08.py` passes **96 pristine-DOL comparisons**: 36 precondition failures, 12 mode-2 cases and 16 mode-3 cases, plus modes 0, 1 and other values. The precondition is `0xFFFF8000` in about 70% of cases. The two bl sites are decoded from the DOL and asserted (0x80080E7C and 0x80080E90); both callees are intercepted and their calls recorded in order. The return value, the flag bytes, the precondition word and the recorded calls are compared in full.

Report: `build/research/whole-routine-func-80080e08-verification.json`

## Build and inventory

- All 89 whole-routine verifiers pass against the changed candidate file.
- Run order: build, Kitchen render, inventory, reconciliation. Inventory: **1,585 / 2,385 routines verified**, 309,120 verified bytes (**37.41% of game code**), 445 assembly fallbacks (451,000 bytes).
- Kitchen render verification passes 1,536 cases; 13-input reconciliation passes at 37.41%.

## Limits

- The build is relocatable and **not a matching DOL**. No boot or gameplay validation was performed.
- Both callees are intercepted, not re-executed.
