# Whole-game checkpoint 367 — func_800BF8CC indexed table dispatch

Date: 2026-10-20  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Change

Added the complete 176-byte routine `func_800BF8CC(index, argument)` to `research/whole_routine_candidates.cpp`. For the table entry at `0x802583F8+0x32C+index×4`, when the entry is nonzero it stores the index at `+0xC`, clears `+0x8` and `+0x14`, stores the entry at `+0x52C`, and calls `func_800C16DC` on it, storing the result at `+0x18`. When that result is nonzero: if the flag word at `+0x0` is nonzero it clears `+0x14` and calls `func_800C12CC(+0x52C, 0, argument, 0)`; otherwise it calls `func_800C11A4(+0x52C)`, sets the flag to 1, and stores `+0x52C` at `+0x530`.

## Verification

`tools/verify_whole_routine_func_800bf8cc.py` passes **128 pristine-DOL comparisons**: table indices 0 to 127, zero and nonzero entries (about 80% nonzero), zero and nonzero flags, and scripted results of `func_800C16DC` (zero or nonzero). `func_800C16DC` returns a scripted value; `func_800C12CC` (four arguments) and `func_800C11A4` are intercepted with their arguments recorded. The 0x540-byte table block is compared in full. All three call targets are decoded from the DOL and asserted.

Report: `build/research/whole-routine-func-800bf8cc-verification.json`

## Build and inventory

- All 47 whole-routine verifiers pass against the changed candidate file.
- Run order: build, Kitchen render, inventory, reconciliation. Inventory: **1,543 / 2,385 routines verified**, 302,772 verified bytes (**36.59% of game code**), 487 assembly fallbacks (457,348 bytes).
- Kitchen render verification passes 1,536 cases; 13-input reconciliation passes at 36.59%.
- Pristine DOL SHA-1 re-checked: unchanged.

## Limits

- The build is relocatable and **not a matching DOL**. No boot or gameplay validation was performed.
- `func_800C12CC` and `func_800C11A4` are intercepted, not recovered; `func_800C16DC` is intercepted with scripted returns, though it has its own verifier.

## Process note

The `func_800BF854` ingest line was present twice in `tools/build_full_game_inventory.py` (the earlier session's entry plus mine); the duplicate was removed.
