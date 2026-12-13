# Whole-game checkpoint 357 — func_800898C4 list-node unlink

Date: 2026-10-20  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Change

Added the complete 124-byte routine `func_800898C4(index, argument)` to `research/whole_routine_candidates.cpp`. The node is `argument - 0x20`. It reads the 12-byte table entry at `index` from the table pointer at `0x802599E8`, unlinks the node (updating the previous node's `+0` link, or the next node's `+4` link), sets the entry tail at `+8`, and stores `func_8008971C(entry+4)` back into `entry+4`.

## Verification

`tools/verify_whole_routine_func_800898c4.py` passes **160 pristine-DOL comparisons**: four table entries and four node-pool members, with random links (including null neighbours and head and tail removal). The original reads the table pointer through `r13`; the verifier sets `r13` to `0x802611A0`, the small-data base that resolves `0x802599E8`. `func_8008971C` is intercepted with its argument compared and a scripted result. The table pointer, the 48-byte entry table and the 256-byte node pool are compared in full. The helper's call target is decoded from the DOL and asserted.

Two of my first argument choices (`0` and `0x20`) put the node pointer outside mapped memory; the verifier now uses only valid pool nodes.

Report: `build/research/whole-routine-func-800898c4-verification.json`

## Build and inventory

- All 38 whole-routine verifiers pass against the changed candidate file.
- Run order: build, Kitchen render, inventory, reconciliation. Inventory: **1,534 / 2,385 routines verified**, 301,888 verified bytes (**36.48% of game code**), 496 assembly fallbacks (458,232 bytes).
- Kitchen render verification passes 1,536 cases; 13-input reconciliation passes at 36.48%.
- Pristine DOL SHA-1 re-checked: unchanged.

## Limits

- The build is relocatable and **not a matching DOL**. No boot or gameplay validation was performed.
- `func_8008971C` is intercepted, not recovered.

## Next work

- `func_80080D8C` (124 bytes).
- Stale older suites from checkpoint 347 remain to be re-run.
