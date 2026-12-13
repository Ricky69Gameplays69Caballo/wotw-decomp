# Whole-game checkpoint 392 — func_8008014C MMIO counter update and two calls

Date: 2026-10-20  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Change

Added the complete 140-byte routine `func_8008014C()` to `research/whole_routine_candidates.cpp`. It reads the word at `0x801ED384` (`a`), writes `0x1000` to `0xCC003000`, and calls `func_800800F0`. If the word at `0x801ED388` (`b`) is nonzero it sets `0x801ED384` to `a + 0x400`, `0x801ED388` to `b - 1`, and uses 0x400 as the count; otherwise it uses the word at `0x801ED38C` as the count and clears that word. It then calls `func_8007FBFC` and `func_8007FC4C(a, count)`.

## Verification

`tools/verify_whole_routine_func_8008014c.py` passes **96 pristine-DOL comparisons** with random globals and both branches of the `b` counter. `func_800800F0` and `func_8007FBFC` are intercepted as void calls; `func_8007FC4C` is intercepted with its two arguments recorded. The `0xCC003000` word (page mapped as ordinary memory) and the globals `0x801ED384..0x801ED390` are compared in full. All three call targets are decoded from the DOL and asserted.

Report: `build/research/whole-routine-func-8008014c-verification.json`

## Build and inventory

- All 67 whole-routine verifiers pass against the changed candidate file.
- Run order: build, Kitchen render, inventory, reconciliation. Inventory: **1,563 / 2,385 routines verified**, 305,504 verified bytes (**36.94% of game code**), 467 assembly fallbacks (454,616 bytes).
- Kitchen render verification passes 1,536 cases; 13-input reconciliation passes at 36.94%.
- Pristine DOL SHA-1 re-checked: unchanged.

## Limits

- The build is relocatable and **not a matching DOL**. No boot or gameplay validation was performed.
- The MMIO write to `0xCC003000` is checked as memory only; its hardware effect is not modeled.
- `func_800800F0`, `func_8007FBFC` and `func_8007FC4C` are intercepted, not re-verified here.
