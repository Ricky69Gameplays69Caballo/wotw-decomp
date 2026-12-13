# Whole-game checkpoint 353 — func_800B3F54 texture-object setup

Date: 2026-10-20  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Change

Added the complete 120-byte routine `func_800B3F54` to `research/whole_routine_candidates.cpp`. It memsets the 32-byte source at `0x801F7940` to `0xFF` with the SDK memset, flushes it with `DCFlushRange` (`0x80089D20`), initializes the texture object at `0x801F7960` with `GXInitTexObj` (`0x800A7350`; 4×4, format 4, zero wrap and mipmap arguments), and sets the flag word at `0x801886C0` to 1.

## Verification

`tools/verify_whole_routine_func_800b3f54.py` passes **64 pristine-DOL comparisons** with random source, texture object and flag contents. `memset` runs from the DOL in both executions; `DCFlushRange` and `GXInitTexObj` are intercepted with ordered argument comparison (eight arguments for `GXInitTexObj`). The source, the 64-byte texture object area and the flag word are compared in full. All three call targets are decoded from the DOL and asserted.

Report: `build/research/whole-routine-func-800b3f54-verification.json`

## Build and inventory

- All 34 whole-routine verifiers pass against the changed candidate file.
- Run order: build, Kitchen render, inventory, reconciliation. Inventory: **1,530 / 2,385 routines verified**, 301,408 verified bytes (**36.41% of game code**), 500 assembly fallbacks (458,712 bytes).
- Kitchen render verification passes 1,536 cases; 13-input reconciliation passes at 36.41%.
- Pristine DOL SHA-1 re-checked: unchanged.

## Limits

- The build is relocatable and **not a matching DOL**. No boot or gameplay validation was performed.
- `GXInitTexObj` and `DCFlushRange` are intercepted, not recovered. Their GPU and cache effects are not modeled.

## Next work

- Stale older suites from checkpoint 347 remain to be re-run.
- Deferred items as listed in checkpoint 348.
