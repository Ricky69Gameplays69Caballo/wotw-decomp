# Whole-game checkpoint 419 — func_800BA3AC GX TEV setup; func_80088140 sizing note

Date: 2026-10-20  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Sizing note

`func_80088140` is listed at 204 bytes, but its real routine is about 0x2C bytes (an indirect `blrl` through the global at 0x801843A4). The listed span also covers `func_8008816C` and `lbl_800881A0`. It is recorded in `research/HARD_ROUTINES_LIST.md` under the sizing problems and is not claimed here. Verifying only its first 44 bytes would leave the 204-byte inventory size overstated.

## Change

Added the complete 204-byte routine `func_800BA3AC()` to `research/whole_routine_candidates.cpp`. Its listed size matches the span up to the next function (`func_800BA478`), so it is not affected by the sizing problem. It issues eight GX calls with fixed arguments: `GXSetTevColorOp(0,0,0,0,1,0)`, `GXSetTevColorIn(0,0xF,0xF,0xF,2)`, `GXSetTevAlphaOp(0,0xE,0,0,1,0)`, `GXSetTevAlphaIn(0,4,7,1,7)`, `GXSetAlphaCompare(7,0,1,7,0)`, `GXSetTevColor(1, copy of the word at 0x80188968)`, `GXSetZMode(0,3,0)` and `GXSetCullMode(0)`.

## Verification

`tools/verify_whole_routine_func_800ba3ac.py` passes **96 pristine-DOL comparisons** with random words at 0x80188968. All eight GX routines are intercepted with their arguments recorded in order; each bl site is decoded from the DOL and asserted (0x800BA3D0, 0x800BA3E8, 0x800BA404, 0x800BA41C, 0x800BA434, 0x800BA44C, 0x800BA45C and 0x800BA464). `GXSetTevColor` receives its color by stack address, so the interception records the copied word's contents, not the address. The routine writes no memory of its own.

Report: `build/research/whole-routine-func-800ba3ac-verification.json`

## Build and inventory

- All 95 whole-routine verifiers pass against the changed candidate file.
- Run order: build, Kitchen render, inventory, reconciliation. Inventory: **1,591 / 2,385 routines verified**, 310,324 verified bytes (**37.57% of game code**), 439 assembly fallbacks (449,796 bytes).
- Kitchen render verification passes 1,536 cases; 13-input reconciliation passes at 37.57%.

## Limits

- The build is relocatable and **not a matching DOL**. No boot or gameplay validation was performed.
- The GX routines are intercepted, not re-executed; the TEV hardware state is not modelled.
