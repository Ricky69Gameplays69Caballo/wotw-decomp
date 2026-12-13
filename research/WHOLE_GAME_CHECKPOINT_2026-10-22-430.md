# Whole-game checkpoint 430 — func_8001FD74 four-entry indirect dispatch

Date: 2026-10-22  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Change

Added `func_8001FD74(object)` (264 bytes) to `research/whole_routine_candidates.cpp`. For four entries it calls `func_800066C8(g+0x4FC, i)` (g = word at 0x801A5B44). A nonzero result sets the entry's flag at `+0x61E0+0xA0*i` to 1. Otherwise it writes the bookkeeping words, calls the indirect target at `[object+0x1C]+0x5C` with `(object + sext16([..]+0x58), i)`, and when that returns nonzero calls it again and stores 0 at the returned pointer + 0x4C. Then, if the mode byte at `+0x2F28+0x90*i` is 0 or `i+3`, it sets the byte to 1 and calls `func_80010844(object+0x2E9C+0x90*i, 0x76)`.

## Verification

`tools/verify_whole_routine_func_8001fd74.py` passes **96 pristine-DOL comparisons**: indirect calls zero times in 8 cases, once in 9, and twice in 79. `func_800066C8` and `func_80010844` are intercepted at their decoded bl sites (0x8001FDB0 and 0x8001FE40). The indirect target is a fixture hook (0x81180000) with recorded arguments and a scripted return. The object, the store block, the glob block and the recorded calls are compared in full.

Fixture bug found and fixed: the scripted indirect-return list was not empty when the first return was zero, so a later iteration's second call wrote through a zero pointer (unmapped). The list is now empty in that case.

## Build and inventory

- All 123 whole-routine verifiers pass against the current candidate file (including the 10/21 batch).
- Run order: sweep, build, Kitchen render, inventory, reconciliation.
- Inventory: **1,622 / 2,387 functions verified**, 316,716 verified bytes (**38.40% of game code**), 410 assembly fallbacks (443,404 bytes).
- Kitchen render verification passes 1,536 cases; 13-input reconciliation passes at 38.40%.

## Note

The candidate file `research/whole_routine_candidates.cpp` was reported as modified on disk by something other than this session. My edit applied cleanly on top of it, and the full sweep still passes. I have not reviewed the changes that are not in this session's context.

## Limits

- The build is relocatable and **not a matching DOL**. No boot or gameplay validation was performed.
- Intercepted callees and the indirect target are not re-executed.
