# Whole-game checkpoint 350 — func_800B2570 threshold clear

Date: 2026-10-19  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Change

Added the complete 116-byte routine `func_800B2570` to `research/whole_routine_candidates.cpp`. It calls `func_800B9AF8(0)`, then, if the halfword at `0x80188876` is nonzero, walks the table at `0x80188690` (count at `0x8018867C`) in 12-byte entries and clears the first halfword of each entry whose value is nonzero and not greater than the threshold.

## Verification

`tools/verify_whole_routine_func_800b2570.py` passes **291 pristine-DOL comparisons**: five thresholds (0 through 0xFFFF) crossed with seven counts (-3 through 16), plus 256 randomized cases. The table is 16 entries with random halfwords. `func_800B9AF8` is intercepted at its call boundary with its argument compared. The 0x30-byte global block and the table are compared in full. The call target is decoded from the DOL and asserted.

A first attempt failed because the fixture wrote the random global block over the table pointer; the fixture order was fixed, and the verifier was re-run. Report: `build/research/whole-routine-func-800b2570-verification.json`.

## Build and inventory

- All 31 whole-routine verifiers pass against the changed candidate file.
- Run order: build, Kitchen render, inventory, reconciliation. Inventory: **1,527 / 2,385 routines verified**, 301,056 verified bytes (**36.37% of game code**), 503 assembly fallbacks (459,064 bytes).
- Kitchen render verification passes 1,536 cases; 13-input reconciliation passes at 36.37%.
- Pristine DOL SHA-1 re-checked: unchanged.

## Limits

- The build is relocatable and **not a matching DOL**. No boot or gameplay validation was performed.
- `func_800B9AF8` is intercepted, not recovered.

## Next work

- `func_800BB914` (116, frontend group), `func_8008EB28` (116).
- Stale older suites from checkpoint 347 remain to be re-run.
- Deferred items as listed in checkpoint 348.
