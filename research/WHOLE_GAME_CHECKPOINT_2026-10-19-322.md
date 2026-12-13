# Whole-game checkpoint 322 — func_800CDA08 whole routine

Date: 2026-10-19  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Change

Added the complete 40-byte routine `func_800CDA08` to `research/whole_routine_candidates.cpp`. It saves the interrupt state from `OSDisableInterrupts` (0x8008B060), calls `func_800CD878` (0x800CD878) with its argument, restores the saved state with `OSRestoreInterrupts` (0x8008B088), and returns 1 in `r3`.

## Verification

`tools/verify_whole_routine_func_800cda08.py` passes **542 pristine-DOL comparisons**. All three callees are intercepted at their call boundaries: the worker receives the argument, the restore receives the disable call's return value, and the event sequence and returned `r3` are compared. Argument and previous-state values cover 0, 1, `0x7FFFFFFF`, `0x80000000`, `0xFFFFFFFF`, `0x8000`, and random values.

Report: `build/research/whole-routine-func-800cda08-verification.json`

## Build and inventory

- Inventory: **1,493 / 2,385 routines verified** (was 1,492), 297,668 verified bytes (35.93% of game code), 537 assembly fallbacks (462,452 bytes).
- Original-source build succeeds. Kitchen render verification passes 1,536 cases. 13-input reconciliation passes.
- All six whole routines in `whole_routine_candidates.cpp` were re-verified after the shared file changed.

## Limits

- The build is relocatable and **not a matching DOL**. No boot or gameplay validation was performed.
- The three callees are intercepted, not recovered. `func_800CD878` in particular is not recovered here.
- The assignment is still in progress.

## Next work

- Continue small game routines: `func_800B6178`, `func_800BF46C`, `func_800BFA78`-style leaves.
- Deferred: `func_8007EDB8` (`r12` return), `func_800ABFD0` (MMIO not mapped by the harness), `func_800C9198` (`OSPanic` with an LR-derived argument).
