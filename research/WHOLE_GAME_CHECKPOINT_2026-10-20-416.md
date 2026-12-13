# Whole-game checkpoint 416 — func_8009FCC0 format predicate; re-rank

Date: 2026-10-20  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Re-rank

With the hard list updated, the shallowest game-code fallbacks are `func_800AE6F4` (176, stack-local iterator), `PSMTXInverse` (200, float matrix), and `func_8009FCC0` (204, no calls). `func_8009FCC0` was taken: it is pure integer logic with no callees. The next zero-call entries are `PSMTXInverse` (deferred for float rounding) and the 204-byte group, which is being re-checked.

## Change

Added the complete 204-byte routine `func_8009FCC0(argument1)` to `research/whole_routine_candidates.cpp`. It is a format predicate: when any of the top 16 bits is set, it passes only when `argument1 + 0x80000000` equals 4 and the halfword at `0x80259630` is not 0xFFFF. It then requires the low two bits to be clear and the byte mask `argument1 & 0xFC` to be one of 4, 8, 0x10, 0x20, 0x40 or 0x80. The table word at `0x80186FC8 + ((argument1 >> 9) & 0x1C)` must be nonzero, and the result is 1 when `(mask << 17) / word` is at least 8, otherwise 0.

## Verification

`tools/verify_whole_routine_func_8009fcc0.py` passes **96 pristine-DOL comparisons**: 29 returning 0 and 67 returning 1. A success-path bias sets the arguments' top 16 bits clear, a mask in the accepted set and a small table word, so the division threshold is crossed. Other cases cover the special argument `0x80000004`, top-16-bit values, low-bit patterns and random words. The routine makes no calls. The return value, the eight-word table and the halfword are compared in full.

Report: `build/research/whole-routine-func-8009fcc0-verification.json`

## Build and inventory

- All 92 whole-routine verifiers pass against the changed candidate file.
- Run order: build, Kitchen render, inventory, reconciliation. Inventory: **1,588 / 2,385 routines verified**, 309,716 verified bytes (**37.49% of game code**), 442 assembly fallbacks (450,404 bytes).
- Kitchen render verification passes 1,536 cases; 13-input reconciliation passes at 37.49%.

## Limits

- The build is relocatable and **not a matching DOL**. No boot or gameplay validation was performed.
- The table and halfword are fixture memory in the verifier; the real values in the game are not checked here.
