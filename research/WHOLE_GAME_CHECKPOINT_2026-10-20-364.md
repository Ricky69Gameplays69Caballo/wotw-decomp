# Whole-game checkpoint 364 — func_800C9F28 MMIO-flag state halfword

Date: 2026-10-20  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Change

Added the complete 88-byte routine `func_800C9F28` to `research/whole_routine_candidates.cpp`. It reads the halfword state at `0x80259880` (through `r13`). If the state is 0 or 1, it returns it unchanged. Otherwise, when the word at `0x800000CC` is zero, it stores 1 if bit `0x2` of the MMIO halfword at `0xCC00206E` is set and 0 if not; when the word is nonzero, it stores 0. It returns the stored halfword.

## Verification

`tools/verify_whole_routine_func_800c9f28.py` passes **309 pristine-DOL comparisons**: seven state values (including 0, 1, 2, 3, 0xFFFF) crossed with five words and seven MMIO values, plus 64 random combinations. The routine makes no calls. The `r13` base is `0x802613A0`, which resolves the `0x84E0` displacement to `0x80259880`. The MMIO page `0xCC000000` is mapped as ordinary memory; its hardware behavior is not modeled.

Report: `build/research/whole-routine-func-800c9f28-verification.json`

## Build and inventory

- All 44 whole-routine verifiers pass against the changed candidate file.
- Run order: build, Kitchen render, inventory, reconciliation. Inventory: **1,540 / 2,385 routines verified**, 302,416 verified bytes (**36.54% of game code**), 490 assembly fallbacks (457,704 bytes).
- Kitchen render verification passes 1,536 cases; 13-input reconciliation passes at 36.54%.
- Pristine DOL SHA-1 re-checked: unchanged.

## Limits

- The build is relocatable and **not a matching DOL**. No boot or gameplay validation was performed.
- The MMIO flag at `0xCC00206E` is checked as memory only; its hardware semantics are not verified.
