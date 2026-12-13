# Whole-game checkpoint 437 — func_8002103C

Date: 2026-10-22  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Change

`func_8002103C(object, index)` (316 bytes original) in `research/whole_routine_candidates.cpp`. It probes func_8000650C with codes 7 and 8, then updates the 0x740-stride entry chosen by the slot word at +0x641C+4*index. The entry's halfword and callback pointer are used for an indirect call, and two helpers, func_800123A8 and func_80012358, run. A final probe chooses between func_8001288C and func_80012988.

## Verification

`tools/verify_whole_routine_func_8002103c.py` passes **96 pristine-DOL comparisons**. The probe, the four helper callees and the two callback stubs (0x81500000, 0x81510000) are intercepted. Only each callee's real argument registers are compared.

## Build and inventory

- Sweep: 132 whole-routine verifiers run, 0 failures.
- Build: `tools/build_original.py` succeeded.
- Kitchen render: 1,536 pristine-DOL cases pass.
- Inventory: **1,631 / 2,387 functions verified**, 319,296 verified bytes (**38.73% of game code**), 401 assembly fallbacks (440,824 bytes).
- Reconcile: 38.73% verified, 61.27% remaining.

## Limits

- The build is relocatable and **not a matching DOL**. No boot or gameplay validation was performed.
- Intercepted callees are not re-executed.
- The goal is not complete: 401 assembly fallbacks remain, and the hard list is still open.
