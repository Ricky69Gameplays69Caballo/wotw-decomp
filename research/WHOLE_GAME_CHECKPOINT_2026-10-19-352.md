# Whole-game checkpoint 352 — func_8008EB28 waiter-list validation

Date: 2026-10-19  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Change

Added the complete 116-byte routine `func_8008EB28(object)` to `research/whole_routine_candidates.cpp`. It walks the list at `object+0x2F4`. For each node it requires `node+0x8 == object` and `func_8008E9F0(node) != 0`; otherwise it returns 0. When the list ends it returns 1.

## Verification

`tools/verify_whole_routine_func_8008eb28.py` passes **400 pristine-DOL comparisons**: lists of 0 to 5 nodes with random owner links (80% matching), random chain order and random node contents, with scripted results for the helper. Both return values occur. `func_8008E9F0` is intercepted at its call boundary (decoded from the DOL at `0x8008EB60` and asserted), with its node argument and scripted result compared. The helper is intercepted rather than run from the DOL because it dereferences pointers into a second structure, which made the random node fixtures read unmapped memory. The object and node region are compared in full.

Report: `build/research/whole-routine-func-8008eb28-verification.json`

## Build and inventory

- All 33 whole-routine verifiers pass against the changed candidate file.
- Run order: build, Kitchen render, inventory, reconciliation. Inventory: **1,529 / 2,385 routines verified**, 301,288 verified bytes (**36.40% of game code**), 501 assembly fallbacks (458,832 bytes).
- Kitchen render verification passes 1,536 cases; 13-input reconciliation passes at 36.40%.
- Pristine DOL SHA-1 re-checked: unchanged.

## Limits

- The build is relocatable and **not a matching DOL**. No boot or gameplay validation was performed.
- `func_8008E9F0` is intercepted, not recovered; its own semantics are not verified here.

## Next work

- The 116-byte group is complete. Next fallbacks are in the 116–120 byte range (`func_800B3F54` at 120, math/scene group) and others from the inventory list.
- Stale older suites from checkpoint 347 remain to be re-run.
- Deferred items as listed in checkpoint 348.
