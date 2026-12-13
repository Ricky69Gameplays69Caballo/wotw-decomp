# Whole-game checkpoint 431 — func_800ADEB0 buffer grow-and-move

Date: 2026-10-22  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Change

Added `func_800ADEB0(object, size)` (264 bytes) to `research/whole_routine_candidates.cpp`. It reads start, end and limit at `+0`, `+4` and `+0xC`. It calls `func_800AD234` first when the size is 0xFFFFFFFF. With `value = max(size, end - start)` it allocates `value + 1` bytes (`func_800C6F38` above 0x80, else `func_800AD198`; zero for `value + 1 == 0`). It copies the live bytes with `func_800C9264`, writes a zero terminator, releases the old buffer (`func_800C6FC8` or `func_800ACF24` on span size), and sets end, limit and start.

## Verification

`tools/verify_whole_routine_func_800adeb0.py` passes **96 pristine-DOL comparisons**. Six callees are intercepted at their decoded bl sites (0x800ADED4, 0x800ADF18, 0x800ADF28, 0x800ADF54, 0x800ADF88, 0x800ADF90). The memmove (`func_800C9264`) is emulated as an overlapping copy of the same memory. The allocators return fixture blocks. Requests of 0xFFFFFFFF (zero-size block) are included; that path writes to address 0, so the verifier maps page 0 on both machines. The object, the data and block fixtures and the recorded calls are compared in full.

## Build and inventory

- All 124 whole-routine verifiers pass against the current candidate file.
- Run order: sweep, build, Kitchen render, inventory, reconciliation.
- Inventory: **1,623 / 2,387 functions verified**, 316,980 verified bytes (**38.43% of game code**), 409 assembly fallbacks (443,140 bytes).
- Kitchen render verification passes 1,536 cases; 13-input reconciliation passes at 38.43%.

## Limits

- The build is relocatable and **not a matching DOL**. No boot or gameplay validation was performed.
- Intercepted callees and the allocators are not re-executed.
