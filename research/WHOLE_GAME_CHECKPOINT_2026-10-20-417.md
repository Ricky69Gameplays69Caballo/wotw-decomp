# Whole-game checkpoint 417 — func_8001FB50 four-entry counter tally

Date: 2026-10-20  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Change

Added the complete 200-byte routine `func_8001FB50(argument1)` to `research/whole_routine_candidates.cpp`. It returns when the byte at `+0xAC` is above 1. Otherwise it tallies four stack counters: for each entry (at `+0x90*i`), when the byte at `+0x2F28` is not 2, it increments the counter selected by the signed byte at `+0x3398`. If every counter is 1 or less, it sets `+0xAC` to 0 and calls `func_80010844(argument1 + 0x20, 0xAE)`; otherwise it sets `+0xAC` to 1 and calls `func_80010844(argument1 + 0x20, 0x77)`.

## Verification

`tools/verify_whole_routine_func_8001fb50.py` passes **96 pristine-DOL comparisons**: 41 early returns, 29 pass cases and 26 fail cases. The object block (0x3600 bytes at 0x81130100) is randomized, with status bytes 0 to 3, entry status bytes 0 to 3 and counter-index bytes 0 to 3. `func_80010844` is intercepted with its two arguments recorded, and both bl sites (0x8001FBF0 and 0x8001FC04) are decoded from the DOL and asserted. The object block and the recorded calls are compared in full.

Report: `build/research/whole-routine-func-8001fb50-verification.json`

## Build and inventory

- All 93 whole-routine verifiers pass against the changed candidate file.
- Run order: build, Kitchen render, inventory, reconciliation. Inventory: **1,589 / 2,385 routines verified**, 309,916 verified bytes (**37.52% of game code**), 441 assembly fallbacks (450,204 bytes).
- Kitchen render verification passes 1,536 cases; 13-input reconciliation passes at 37.52%.

## Limits

- The build is relocatable and **not a matching DOL**. No boot or gameplay validation was performed.
- Counter indices outside 0..3 are outside the verified set. The original writes outside its counters for those, and the verifier cannot compare writes to the stack.
- `func_80010844` is intercepted, not re-executed.
