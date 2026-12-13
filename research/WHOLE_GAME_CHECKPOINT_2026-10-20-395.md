# Whole-game checkpoint 395 — func_800C1C6C object teardown

Date: 2026-10-20  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Change

Added the complete 152-byte routine `func_800C1C6C()` to `research/whole_routine_candidates.cpp`. It clears the word at `0x8020497C`. If the flag at `0x8025975C` (through `r13`) is nonzero, it calls `func_800CCB28(ptr, 0)` and then `func_800D00C8(object + 8)` for each of the two objects named by the words at `0x80204A24` and `0x80204A28`, but only when the object's word at `+4` is nonzero; it then clears the flag. Finally it clears the word at `0x80204978`.

## Verification

`tools/verify_whole_routine_func_800c1c6c.py` passes **96 pristine-DOL comparisons**: flag zero and nonzero, valid object pointers, and inner pointers zero or valid. The two callees are intercepted and their arguments compared in order. The flag, the `0x80204960` block, the `0x80204978` word and the 0x400-byte object block are compared in full. All four `bl` call sites are decoded from the DOL and asserted.

Report: `build/research/whole-routine-func-800c1c6c-verification.json`

## Build and inventory

- Re-ran all 70 whole-routine verifiers after changing the candidate file (their reports record its SHA-256). All pass.
- An earlier inventory run showed 1,487 verified only because the other verifiers' reports were stale against the changed candidate file; rerunning them fixed it.
- Run order: build, Kitchen render, inventory, reconciliation. Inventory: **1,566 / 2,385 routines verified**, 305,948 verified bytes (**37.00% of game code**), 464 assembly fallbacks (454,172 bytes).
- Kitchen render verification passes 1,536 cases; 13-input reconciliation passes at 37.00%.

## Limits

- The build is relocatable and **not a matching DOL**. No boot or gameplay validation was performed.
- `func_800CCB28` and `func_800D00C8` are intercepted, not recovered.
