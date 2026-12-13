# Whole-game checkpoint 376 — func_800ACF24 table-slot exchange

Date: 2026-10-20  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Change

Added the complete 132-byte routine `func_800ACF24(argument1, argument2)` to `research/whole_routine_candidates.cpp`. It calls `func_80088140`, then exchanges a table slot: the index is `((argument2 - 1) >> 1) & ~3` into the table at `0x80188344`; the word at `argument1` receives the slot's old value, and the slot becomes `argument1`.

The original stages values on the stack and writes them through a node pointer's link (`p+4`). Tracing the sequence shows the link is restored to its old value by the end, so only the slot exchange is observable. The candidate reflects that net effect.

## Verification

`tools/verify_whole_routine_func_800acf24.py` passes **96 pristine-DOL comparisons**: `argument2` in 1 to 64, `argument1` pointing into a RAM pool, and random node links and table contents. `func_80088140` is intercepted and returns a scripted node pointer. The call, the 0x40-byte table, the word at `argument1` and the full node region are compared. The call target is decoded from the DOL and asserted.

Report: `build/research/whole-routine-func-800acf24-verification.json`

## Build and inventory

- All 51 whole-routine verifiers pass against the changed candidate file.
- Run order: build, Kitchen render, inventory, reconciliation. Inventory: **1,547 / 2,385 routines verified**, 303,288 verified bytes (**36.66% of game code**), 483 assembly fallbacks (456,832 bytes).
- Kitchen render verification passes 1,536 cases; 13-input reconciliation passes at 36.66%.
- Pristine DOL SHA-1 re-checked: unchanged.

## Limits

- The build is relocatable and **not a matching DOL**. No boot or gameplay validation was performed.
- The stack-staged temporaries are internal to the original and are not compared; the claim covers the observable memory and call effects only. The equality condition (`p+4` not aliasing `p`) is assumed; the verifier's node layout satisfies it.
- `func_80088140` is intercepted, not recovered.
