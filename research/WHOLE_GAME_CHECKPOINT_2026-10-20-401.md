# Whole-game checkpoint 401 — func_8008DFB0 linked-list validation

Date: 2026-10-20  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Change

Added the complete 156-byte routine `func_8008DFB0(argument1)` to `research/whole_routine_candidates.cpp`. It reads a pair of list ends from `argument1` and `argument1+4`. It returns 0 when the first end has a next link at `+0x2E4` or the second end has a previous link at `+0x2E0`. Otherwise it walks backward from the first end via `+0x2E0`, checking each node's neighbours point back to it (`previous->+0x2E4 == current`, `next->+0x2E0 == current`), and returns 1 when the walk ends without a mismatch. The routine makes no calls.

## Verification

`tools/verify_whole_routine_func_8008dfb0.py` passes **96 pristine-DOL comparisons**. The fixture is eight nodes 0x300 bytes apart, with previous links that always point to lower-indexed nodes (so the walk is finite) and free next links (so the consistency checks can fail). The pair ends are random, chain ends, or null. Both outcomes occur in the run: 61 zero returns and 35 one returns. The return value, the node block and the pair words are compared in full.

Report: `build/research/whole-routine-func-8008dfb0-verification.json`

## Build and inventory

- All 76 whole-routine verifiers pass against the changed candidate file.
- Run order: build, Kitchen render, inventory, reconciliation. Inventory: **1,572 / 2,385 routines verified**, 306,860 verified bytes (**37.12% of game code**), 458 assembly fallbacks (453,260 bytes).
- Kitchen render verification passes 1,536 cases; 13-input reconciliation passes at 37.12%.

## Limits

- The build is relocatable and **not a matching DOL**. No boot or gameplay validation was performed.
- A previous-link cycle would make the original loop forever, so the fixture never generates one. Cyclic lists are outside the verified input space.
