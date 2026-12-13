# Whole-game checkpoint 368 — func_800C124C flag-gated setup

Date: 2026-10-20  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Change

Added the complete 128-byte routine `func_800C124C(object)` to `research/whole_routine_candidates.cpp`. It returns unless the flag at `0x80259730` is nonzero. It then calls `func_800C03A8(0x800F9200)`. If the flag at `0x80259758` is zero it calls `func_800C03A8(0x800F921C)` and returns. Otherwise it clears that flag, calls `func_800C1C6C`, clears `object+0xC`, calls `func_800C1840` and `func_800C191C`, and clears the flag at `0x80259760`.

## Verification

`tools/verify_whole_routine_func_800c124c.py` passes **96 pristine-DOL comparisons**: the gate flag and branch flag set to zero, one, and random values, with random object contents. The four callees are intercepted at their call boundaries, and their order and the `func_800C03A8` arguments are recorded. The small-data region `0x80259720..0x80259770` and the object's first 32 bytes are compared in full. The `r13` base is `0x802613A0`, and every call target is decoded from the DOL and asserted.

Report: `build/research/whole-routine-func-800c124c-verification.json`

## Build and inventory

- All 48 whole-routine verifiers pass against the changed candidate file.
- Run order: build, Kitchen render, inventory, reconciliation. Inventory: **1,544 / 2,385 routines verified**, 302,900 verified bytes (**36.61% of game code**), 486 assembly fallbacks (457,220 bytes).
- Kitchen render verification passes 1,536 cases; 13-input reconciliation passes at 36.61%.
- Pristine DOL SHA-1 re-checked: unchanged.

## Skipped

- `func_8008BC40` (112 bytes, OS range) was examined and skipped as too hard for now: it writes HID0 through SPR `0x3f0`, spins on the timebase, writes DI MMIO, and ends in an unconditional spin loop. It remains an assembly fallback.

## Limits

- The build is relocatable and **not a matching DOL**. No boot or gameplay validation was performed.
- The four callees are intercepted, not recovered.
