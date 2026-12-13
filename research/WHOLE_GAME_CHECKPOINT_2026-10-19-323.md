# Whole-game checkpoint 323 — func_800BF46C whole routine

Date: 2026-10-19  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Change

Added the complete 84-byte routine `func_800BF46C` to `research/whole_routine_candidates.cpp`. It calls `func_800BE498` and `func_800C036C`. Then, when the small-data word at `0x80259704` and the word at `0x80254B48` are both nonzero, it calls `func_800C27AC`, calls `func_800BF340` if that returns nonzero, and calls `func_800C0368`.

## Verification

`tools/verify_whole_routine_func_800bf46c.py` passes **292 pristine-DOL comparisons**. The verifier compares the complete call sequence and the return value of `func_800C27AC` across every combination of the gate values (zero, one, and random) for both words and for the return value. All five callees are intercepted at their call boundaries; their addresses are decoded from the DOL `bl` instructions and asserted.

The small-data load in the original is `lwz r0, -31900(r13)`. The verifier sets `r13` so that this load reads `0x80259704`. The candidate uses the absolute address, so this alignment is a documented assumption rather than a property of the candidate: in the running game `r13` must hold that value for the candidate to match.

Report: `build/research/whole-routine-func-800bf46c-verification.json`

## Build and inventory

- Inventory: **1,494 / 2,385 routines verified** (was 1,493), 297,752 verified bytes (35.94% of game code), 536 assembly fallbacks (462,368 bytes).
- Original-source build succeeds. Kitchen render verification passes 1,536 cases. 13-input reconciliation passes.
- The other whole routines in `whole_routine_candidates.cpp` were re-verified after the shared file changed.

## Limits

- The build is relocatable and **not a matching DOL**. No boot or gameplay validation was performed.
- All five callees are intercepted, not recovered.
- The assignment is still in progress.

## Deferred

- `func_800B6178` is a varargs register-save prologue (stores `r4`–`r10` and `f1`–`f8` to the caller's frame). It has no clean C equivalent, so it is not recovered here.
- `func_8007EDB8` (returns in `r12`), `func_800ABFD0` (MMIO the harness does not map), and `func_800C9198` (`OSPanic` with an LR-derived argument) remain deferred as noted earlier.
