# Whole-game checkpoint 414 — func_800A2598 CARD control block checksum

Date: 2026-10-20  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Change

Added the complete 196-byte routine `func_800A2598(argument1, argument2)` to `research/whole_routine_candidates.cpp`. It returns -128 unless argument1 is 0 or 1. It then gets the control block for the channel from `__CARDGetControlBlock` (0x8009E3AC) and returns the status when negative. Otherwise it XORs the words at `+0`, `+8`, `+0x10` and `+0x18` of the block's data (at its `+0x80` pointer) into output word 0, and the words at `+4`, `+0xC`, `+0x14` and `+0x1C` into output word 1. It returns the result of `__CARDPutControlBlock` (0x8009E464) on the block.

## Verification

`tools/verify_whole_routine_func_800a2598.py` passes **96 pristine-DOL comparisons**: 33 out-of-range channels (returning -128 with no getter call), 30 getter status errors, and 33 checksum cases. The getter and putter bl sites are decoded from the DOL and asserted (0x800A25C8 and 0x800A2644). The getter is intercepted: it writes a block address through the pointer it receives and returns a scripted status. The putter is intercepted with a scripted return. The output words, the 0x20-byte data block, the return value and the recorded calls are compared in full.

Report: `build/research/whole-routine-func-800a2598-verification.json`

## Build and inventory

- All 90 whole-routine verifiers pass against the changed candidate file.
- Run order: build, Kitchen render, inventory, reconciliation. Inventory: **1,586 / 2,385 routines verified**, 309,316 verified bytes (**37.44% of game code**), 444 assembly fallbacks (450,804 bytes).
- Kitchen render verification passes 1,536 cases; 13-input reconciliation passes at 37.44%.

## Limits

- The build is relocatable and **not a matching DOL**. No boot or gameplay validation was performed.
- Both CARD routines are intercepted, not re-executed; the memory-card hardware is not modelled.
