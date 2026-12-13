# Whole-game checkpoint 428 — func_8009E8C0 CARD block allocation

Date: 2026-10-22  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Change

Added `func_8009E8C0(channel, count)` (280 bytes) to `research/whole_routine_candidates.cpp`. It works on the CARD block at `0x801EF950 + channel * 0x110`: returns -3 when the block's first word is zero and -9 when the table's halfword `+6` is below the request (which is then reduced). A cursor (table `+8`) advances through the table's halfword array, clamped to 5 when below 5 or at or above the block's bound (`+0x10`). Each free slot found is linked into a chain (head stored at block `+0xBE`) and marked 0xFFFF. A visit count above the bound minus 5 returns -6. The cursor is saved to table `+8`, and the result is that of `func_8009EA74(channel, table)`.

## Verification

`tools/verify_whole_routine_func_8009e8c0.py` passes **96 pristine-DOL comparisons** over channels 0 and 1, with the -3, -9 and -6 error paths and the allocation path all occurring. `func_8009EA74` is intercepted at its tail-call site (0x8009E9BC, decoded and asserted) with both arguments recorded and its return scripted. Both CARD blocks, the table and the recorded call are compared in full.

Two port errors were found by the verifier and fixed: the index mask in `rlwinm r6, r11, 1, 15, 30` keeps bits 1–16 (`0x1FFFE`), not 1–15; and the cursor clamp condition was inverted (the original clamps when the cursor is below 5 or at or above the bound). A trace of the original (unicorn PC log) confirmed the second.

## Build and inventory

- All 122 whole-routine verifiers pass against the current candidate file.
- Run order: sweep, build, Kitchen render, inventory, reconciliation.
- Inventory: **1,621 / 2,387 functions verified**, 316,452 verified bytes (**38.36% of game code**), 411 assembly fallbacks (443,668 bytes).
- Kitchen render verification passes 1,536 cases; 13-input reconciliation passes at 38.36%.

## Still open

- Hard list (`research/HARD_ROUTINES_LIST.md`): `PSMTXInverse`, `func_800AE6F4`, `func_800815C8`, the FPU context pair `func_8007EB64`/`func_8007EC8C`, and the others listed there.
- The game is not fully decompiled: 411 fallbacks remain.

## Limits

- The build is relocatable and **not a matching DOL**. No boot or gameplay validation was performed.
- Intercepted callees are not re-executed.
