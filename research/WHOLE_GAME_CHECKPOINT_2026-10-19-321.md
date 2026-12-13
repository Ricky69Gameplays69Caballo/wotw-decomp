# Whole-game checkpoint 321 — func_800B3FCC whole routine

Date: 2026-10-19  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Change

Added the complete 76-byte routine `func_800B3FCC` to `research/whole_routine_candidates.cpp`. It runs `func_800B3F54` (0x800B3F54) once when the flag at `0x801886C0` is zero, then calls `GXLoadTexObj` (0x800A78E4) with the texture object at `0x801F7960` and its argument as the id.

## Verification

`tools/verify_whole_routine_func_800b3fcc.py` passes **542 pristine-DOL comparisons**. Both callees are intercepted at their call boundaries with arguments and counts compared; the texture-object bytes are compared as well. Flag values cover 0, 1, 2, `0xFFFFFFFF`, `0x80000000`, and random; arguments cover 0, 1, `0xFFFFFFFF`, `0x7FFFFFFF`, and random.

A first attempt had the `GXLoadTexObj` call site wrong (I decoded the wrong `bl`). The verifier's address assertion caught it; the constants are now corrected.

Report: `build/research/whole-routine-func-800b3fcc-verification.json`

## Build and inventory

- Inventory: **1,492 / 2,385 routines verified** (was 1,491), 297,592 verified bytes (35.92% of game code), 538 assembly fallbacks (462,528 bytes).
- Original-source build succeeds. Kitchen render verification passes 1,536 cases. 13-input reconciliation passes.
- The five whole routines in `whole_routine_candidates.cpp` were all re-verified after the shared file changed.

## Limits

- The build is relocatable and **not a matching DOL**. No boot or gameplay validation was performed.
- `func_800B3F54` and `GXLoadTexObj` are intercepted, not recovered.
- The assignment is still in progress.

## Next work

- Continue small game routines: `func_800CDA08`, `func_800B6178`, `func_800BF46C`, `func_800BFC30`-style void routines.
- Deferred: `func_8007EDB8` (`r12` return), `func_800ABFD0` (MMIO not mapped by the harness), `func_800C9198` (`OSPanic` with an LR-derived argument).
