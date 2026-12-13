# Whole-game checkpoint 422 — func_8008E9F0 and func_800C2DE8

Date: 2026-10-22  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Changes (each verifier passes against the pristine DOL)

1. **`func_8008E9F0`** (256 bytes): validates a doubly linked list like `func_8008DFB0`, and additionally checks each node's halfword at `+0x2C8` is 4 and its signed word at `+0x2D0` does not decrease along the backward walk; the result depends on the pair words at `+8` and `+0xC`. 96 cases (72 zero, 24 one). The fixture was biased toward valid chains after a first run returned 1 only 8 times.
2. **`func_800C2DE8`** (256 bytes): best-fit search over up to four 12-byte table entries at `0x80204C9C` (count at `0x80259788`), then a whole-entry or front-split allocation. 96 cases (47 none, 42 whole, 7 split). The split path has only 7 cases; it is exercised but not heavily.

## Build and inventory

- All 115 whole-routine verifiers pass against the current candidate file.
- Run order: build, Kitchen render, inventory, reconciliation.
- Inventory: **1,614 / 2,387 functions verified**, 314,608 verified bytes (**38.12% of game code**), 418 assembly fallbacks (445,512 bytes).
- Kitchen render verification passes 1,536 cases; 13-input reconciliation passes at 38.12%.
- Duplicate ingest lines: none.

## Still open

- Hard, skipped under the goal: `PSMTXInverse`, `func_800AE6F4`, `func_800815C8`.
- Next feasible fallbacks: `func_800916A8` (244, OS interrupts and `func_80091544`), `sqrt` (248), `func_800C2DE8`'s neighbour `func_800C2EE8` is already verified in the unseen batch.
- The twelve routines from the unseen 10/21 batch are verified by the sweep; their source has not been reviewed here.

## Limits

- The build is relocatable and **not a matching DOL**. No boot or gameplay validation was performed.
- Intercepted callees are not re-executed.
