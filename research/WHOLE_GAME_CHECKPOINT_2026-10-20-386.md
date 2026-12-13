# Whole-game checkpoint 386 — func_8007F67C device handshake

Date: 2026-10-20  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Change

Added the complete 136-byte routine `func_8007F67C()` to `research/whole_routine_candidates.cpp`. It runs a device handshake: `func_8007FAB4`, a poll of `func_8007FB1C` until nonzero, a loop of `func_8007FAE0` while the status is `0xFF`, then `func_8007FAE0`, `func_8007FB5C(1)`, `func_8007FAE0`, a second poll and `0xFF` loop, `func_8007FAE0`, and finally returns the result of `func_8007FB90` after a short delay and `func_8007FACC`.

## Verification

`tools/verify_whole_routine_func_8007f67c.py` passes **96 pristine-DOL comparisons**. Status sequences are scripted (zero, `0xFF` and other values), and each finite script ends in a value that stops every poll. The device calls are intercepted with the ordered event sequence compared; `func_8007FB5C` records its argument. `func_8007FB90` returns a random result. The short delay loop runs from the DOL. All seven call targets are decoded from the DOL and asserted.

A first attempt had a wrong call site for `func_8007FB90` (`0x8007F6DC` is an `mr`; the call is at `0x8007F6D8`). The verifier caught it before any pass.

Report: `build/research/whole-routine-func-8007f67c-verification.json`

## Build and inventory

- All 61 whole-routine verifiers pass against the changed candidate file.
- Run order: build, Kitchen render, inventory, reconciliation. Inventory: **1,557 / 2,385 routines verified**, 304,680 verified bytes (**36.84% of game code**), 473 assembly fallbacks (455,440 bytes).
- Kitchen render verification passes 1,536 cases; 13-input reconciliation passes at 36.84%.
- Pristine DOL SHA-1 re-checked: unchanged.

## Limits

- The build is relocatable and **not a matching DOL**. No boot or gameplay validation was performed.
- The device functions are intercepted, not recovered. The hardware protocol they implement is not verified beyond the call order.
