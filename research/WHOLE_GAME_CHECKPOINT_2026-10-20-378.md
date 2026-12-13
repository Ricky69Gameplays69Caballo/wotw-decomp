# Whole-game checkpoint 378 — func_800BF2B8 indexed block copy; ranking fixed

Date: 2026-10-20  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Change

Added the complete 136-byte routine `func_800BF2B8()` to `research/whole_routine_candidates.cpp`. It copies 0x338 bytes from `0x80254D40 + counter × 0x338` to `0x80254840`, where the counter is at `0x80259700` (through `r13`). It then decrements the counter and sets the word at `0x80259704` to 1. The routine makes no calls.

## Verification

`tools/verify_whole_routine_func_800bf2b8.py` passes **97 pristine-DOL comparisons**: counter values 0 to 8 and 88 random cases with random source and destination contents. The destination, the 9-block source table, the counter and the flag word are compared in full. The `r13` base is `0x802613A0`.

Report: `build/research/whole-routine-func-800bf2b8-verification.json`

## Ranking fix

The fallback ranking had a bug: local `lbl_` labels were treated as routine boundaries, which reset the call count of the enclosing routine. The ranking now uses only `.global` lines and `func_`/`fun_` labels as boundaries. With that, leaves with no `bl` (for example `func_800BF2B8`) show as zero-call routines.

## Build and inventory

- All 53 whole-routine verifiers pass against the changed candidate file.
- Run order: build, Kitchen render, inventory, reconciliation. Inventory: **1,549 / 2,385 routines verified**, 303,556 verified bytes (**36.69% of game code**), 481 assembly fallbacks (456,564 bytes).
- Kitchen render verification passes 1,536 cases; 13-input reconciliation passes at 36.69%.
- Pristine DOL SHA-1 re-checked: unchanged.

## Limits

- The build is relocatable and **not a matching DOL**. No boot or gameplay validation was performed.
- Hard routines remain listed in `research/HARD_ROUTINES_LIST.md`.
