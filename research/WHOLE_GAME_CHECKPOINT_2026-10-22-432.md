# Whole-game checkpoint 432 — func_80021850 table byte step with sound

Date: 2026-10-22  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Change

Added `func_80021850(object, index)` (268 bytes) to `research/whole_routine_candidates.cpp`. It returns unless the probe `func_8000650C(F, 7, index)` or `func_8000650C(F, 8, index)` is nonzero, where F is the word at `g+0x4FC` and g is the glob pointer at 0x801A5B44. The weight `w` is the word at `object+0x641C+4*index`. The table byte at `(word g+0x518 + 0x564) + 23*w` is incremented when the first probe is nonzero and the byte is at most 4, or decremented when the first probe is zero and the byte is nonzero. Either change calls `StartFeSound__6CAudioi` (0x8007AAAC) with the word at `g+0x2D894` and 4.

## Verification

`tools/verify_whole_routine_func_80021850.py` passes **96 pristine-DOL comparisons** (34 with a sound, 62 silent). The probe `func_8000650C` (0x8000650C) is intercepted at its three decoded call sites, and `StartFeSound` (0x8007AAAC) at its two decoded sites. Each records its arguments and the probe returns a scripted value.

Fix recorded: the sound-object offset is `0x30000 − 0x276C = 0x2D894` (not `0x2D694`). The first verifier run exposed the error, because the glob fixture was too short to hold the word.

## Build and inventory

- All 125 whole-routine verifiers pass.
- Run order: sweep, build, Kitchen render, inventory, reconciliation.
- Inventory: **1,624 / 2,387 functions verified**, 317,248 verified bytes (**38.47% of game code**), 408 assembly fallbacks (442,872 bytes).
- Kitchen render verification passes 1,536 cases; 13-input reconciliation passes at 38.47%.

## Limits

- The build is relocatable and **not a matching DOL**. No boot or gameplay validation was performed.
- The probe and `StartFeSound` are intercepted, not re-executed.
