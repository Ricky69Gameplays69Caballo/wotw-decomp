# Whole-game checkpoint 406 — func_8008971C free-block insertion with coalescing

Date: 2026-10-20  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Selection

Re-ranked the game-code fallbacks (SDK-prefixed names and the hard list excluded) by size and by unresolved callees. Among the 172-byte routines, `func_8008971C` and `func_800816B4` make no `bl` calls; `func_8008971C` was taken first.

## Change

Added the complete 172-byte routine `func_8008971C(argument1, argument2)` to `research/whole_routine_candidates.cpp`. It walks an address-sorted list of blocks (previous link at +0, next link at +4, size at +8) from the head in argument1 while the block in argument2 lies above each entry. It links the block between its neighbours, merges it with the following block when it ends where that block starts, and merges it with the preceding block when that block ends where this one starts. It returns the block itself when it has no predecessor, and otherwise the original head.

## Verification

`tools/verify_whole_routine_func_8008971c.py` passes **96 pristine-DOL comparisons**: 30 returned the block and 66 returned the head. Each case builds a random address-sorted subset of eight slots, inserts a block from a free slot, and uses sizes of 0x10 to 0x80 so adjacency (and both merge paths) occurs often. The routine makes no calls, so nothing is intercepted. The return value and the whole 0x300-byte slot region are compared in full. Lists are address-sorted, so the walk always ends.

Report: `build/research/whole-routine-func-8008971c-verification.json`

## Build and inventory

- All 81 whole-routine verifiers pass against the changed candidate file.
- Run order: build, Kitchen render, inventory, reconciliation. Inventory: **1,577 / 2,385 routines verified**, 307,676 verified bytes (**37.23% of game code**), 453 assembly fallbacks (452,444 bytes).
- Kitchen render verification passes 1,536 cases; 13-input reconciliation passes at 37.23%.

## Limits

- The build is relocatable and **not a matching DOL**. No boot or gameplay validation was performed.
- The fixture does not generate unsorted or cyclic lists; the original does not terminate on cyclic lists.
