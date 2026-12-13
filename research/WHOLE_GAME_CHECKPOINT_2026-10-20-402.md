# Whole-game checkpoint 402 — func_800BBDEC entry clear or SDK-callee pair

Date: 2026-10-20  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Change

Added the complete 160-byte routine `func_800BBDEC(argument1, argument2)` to `research/whole_routine_candidates.cpp`. It does nothing unless argument2 is exactly 0xFFFF. Then, when argument1 is nonzero, it clears three words (+0x20, +0x24, +0x28) in each of two 0x2C-byte entries starting at 0x801F9238 (the loop runs twice, the second entry at +0x2C). When argument1 is zero, it calls `func_800E4F50` on 0x801F9264 and then on 0x801F9238.

`func_800E4F50` is `SDK_MIDDLEWARE` in the progress report (32 bytes), so it is intercepted here rather than recovered.

## Verification

`tools/verify_whole_routine_func_800bbdec.py` passes **96 pristine-DOL comparisons**. argument1 is zero or nonzero; argument2 is exactly 0xFFFF in half the cases and near values otherwise (0x1FFFF, 0xFFFE, 0xFFFF with random high bits, random). The 0x80-byte block at 0x801F9238 is random in each case. The bl site at 0x800BBE6C is decoded and asserted to target `func_800E4F50`; `func_800E4F50` is intercepted with its argument recorded in order. The recorded calls and the whole block are compared in full.

Report: `build/research/whole-routine-func-800bbdec-verification.json`

## Build and inventory

- All 77 whole-routine verifiers pass against the changed candidate file.
- Run order: build, Kitchen render, inventory, reconciliation. Inventory: **1,573 / 2,385 routines verified**, 307,020 verified bytes (**37.14% of game code**), 457 assembly fallbacks (453,100 bytes).
- Kitchen render verification passes 1,536 cases; 13-input reconciliation passes at 37.14%.

## Limits

- The build is relocatable and **not a matching DOL**. No boot or gameplay validation was performed.
- `func_800E4F50` is intercepted, not recovered.
