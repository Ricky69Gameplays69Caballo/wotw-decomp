# Whole-game checkpoint 349 — func_800B2384 init routine

Date: 2026-10-19  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Change

Added the complete 116-byte routine `func_800B2384` to `research/whole_routine_candidates.cpp`. It allocates 32-byte-aligned storage with `PSR_Malloc` (`0x800B9E80`) using the size at `0x80188884+0x44`, stores the pointer to `0x80188660`, clears that storage with the SDK `memset` (`0x80082874`) using the size re-read after the call, calls `func_800B2310`, clears `0x80188670`, and clears the 0x200-byte block at `0x801F031C`.

## Verification

`tools/verify_whole_routine_func_800b2384.py` passes **152 pristine-DOL comparisons**: eight sizes (0 through 0x200) crossed with three returned pointers and random fills, plus 128 randomized cases. `PSR_Malloc` and `func_800B2310` are intercepted, with ordered argument and call comparison; `memset` runs from the DOL in both executions. The size word, the globals, the allocated region and the table are compared in full. All three call targets are decoded from the DOL and asserted.

Report: `build/research/whole-routine-func-800b2384-verification.json`

## Build and inventory

- All 30 whole-routine verifiers pass against the changed candidate file.
- Run order: build, Kitchen render, inventory, reconciliation. Inventory: **1,526 / 2,385 routines verified**, 300,940 verified bytes (**36.35% of game code**), 504 assembly fallbacks (459,180 bytes).
- Kitchen render verification passes 1,536 cases; 13-input reconciliation passes at 36.35%.
- Pristine DOL SHA-1 re-checked: unchanged.

## Limits

- The build is relocatable and **not a matching DOL**. No boot or gameplay validation was performed.
- `func_800B2310` is intercepted, not recovered; its effects are outside this claim.
- `PSR_Malloc` is intercepted with a scripted pointer; the real allocator is not verified here.

## Next work

- `func_800B2570` (116), `func_800BB914` (116), `func_8008EB28` (116).
- Stale older suites from checkpoint 347 remain to be re-run.
- Deferred items as listed in checkpoint 348.
