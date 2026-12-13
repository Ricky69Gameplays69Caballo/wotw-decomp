# Whole-game checkpoint 351 — func_800BB914 entry-flag scan

Date: 2026-10-19  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Change

Added the complete 116-byte routine `func_800BB914` to `research/whole_routine_candidates.cpp`. It walks the 32-byte entries of the table whose base pointer is at `0x801F7D80` (count at `0x801F7D84`). For each index while the entry's flag byte at `+0x1F` is zero, it calls `func_800BAF00(index & 0xFFFF)`, then retries the same index (decrement and increment at the loop tail, as in the original).

## Verification

`tools/verify_whole_routine_func_800bb914.py` passes **236 pristine-DOL comparisons**: counts 0 through 8 with twelve random table and script combinations each, plus 128 randomized cases. `func_800BAF00` is intercepted at its call boundary; the intercept records its index argument and writes a scripted flag value into that entry. The script is finite and falls back to 1, so the retry loop terminates identically in both runs. The global block and the 8-entry table are compared in full. The call target is decoded from the DOL and asserted.

Report: `build/research/whole-routine-func-800bb914-verification.json`

## Build and inventory

- All 32 whole-routine verifiers pass against the changed candidate file.
- Run order: build, Kitchen render, inventory, reconciliation. Inventory: **1,528 / 2,385 routines verified**, 301,172 verified bytes (**36.38% of game code**), 502 assembly fallbacks (458,948 bytes).
- Kitchen render verification passes 1,536 cases; 13-input reconciliation passes at 36.38%.
- Pristine DOL SHA-1 re-checked: unchanged.

## Limits

- The build is relocatable and **not a matching DOL**. No boot or gameplay validation was performed.
- `func_800BAF00` is intercepted, not recovered; the real flag semantics are not verified here.

## Next work

- `func_8008EB28` (116).
- Stale older suites from checkpoint 347 remain to be re-run.
- Deferred items as listed in checkpoint 348.
