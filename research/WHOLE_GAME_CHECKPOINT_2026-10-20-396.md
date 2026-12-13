# Whole-game checkpoint 396 — func_800D1450 list unlink

Date: 2026-10-20  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Change

Added the complete 148-byte routine `func_800D1450(node)` to `research/whole_routine_candidates.cpp`. It clears `node+8`, sets `node+0` to 3, then unlinks `node` from a doubly linked list. The head is at `0x80259EDC`, the tail at `0x80259ED8` and the cursor at `0x80259EE0`; `+0x38` is the next link and `+0x3C` the previous link. A head is replaced by its next link (or the list is emptied, clearing the cursor and tail); a tail is replaced by its previous link and the cursor is set to the head; a middle node is spliced out and the cursor is set to its next link. The routine makes no calls.

## Verification

`tools/verify_whole_routine_func_800d1450.py` passes **96 pristine-DOL comparisons**. Each case builds a valid list of 1 to 6 fixture nodes with head, tail and cursor globals (cursor null or a member) and removes a random member, covering head, tail, middle and single-node lists. The 12-byte global block and the 0x200-byte node block are compared in full.

Report: `build/research/whole-routine-func-800d1450-verification.json`

## Build and inventory

- A first verifier run used a cursor fixture that treated index 0 as both a node and null; fixed to use `None` for null before the passing run.
- All 71 whole-routine verifiers pass against the changed candidate file.
- Run order: build, Kitchen render, inventory, reconciliation. Inventory: **1,567 / 2,385 routines verified**, 306,096 verified bytes (**37.02% of game code**), 463 assembly fallbacks (454,024 bytes).
- Kitchen render verification passes 1,536 cases; 13-input reconciliation passes at 37.02%.

## Limits

- The build is relocatable and **not a matching DOL**. No boot or gameplay validation was performed.
- The list globals are named by their role in this routine only; their wider use in the game has not been checked.
