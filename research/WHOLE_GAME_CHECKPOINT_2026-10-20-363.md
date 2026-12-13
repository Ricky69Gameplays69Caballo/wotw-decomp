# Whole-game checkpoint 363 — fun_80088FC0 decrementer handler registration

Date: 2026-10-20  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Change

Added the complete 88-byte routine `fun_80088FC0` to `research/whole_routine_candidates.cpp`. It queries the exception handler for vector 8 (`__OSGetExceptionHandler`, `0x80088E24`). When that handler is not `DecrementerExceptionHandler` (`0x8008962C`), it clears the words at `0x802599E0` and `0x802599E4`, installs `DecrementerExceptionHandler` for vector 8 (`__OSSetExceptionHandler`, `0x80088E08`), and registers the reset function `0x801845A0` (`OSRegisterResetFunction`, `0x8008BBBC`).

## Verification

`tools/verify_whole_routine_fun_80088fc0.py` passes **96 pristine-DOL comparisons**: the handler query returns the decrementer handler about half of the time and other values otherwise. The three OS calls are intercepted with ordered calls and arguments compared; the two words at `0x802599E0` are compared in full. All three call targets are decoded from the DOL and asserted.

Three first-attempt errors were caught by the verifier and corrected: the `OSRegisterResetFunction` address (`0x8008BBBC`, not `0x8008ABBC`); the decrementer handler address (`0x8008962C`, since the `addi` offset `0x962C` borrows from the `lis 0x8009`); and the `r13` small-data base (`0x802613A0`, not `0x802611A0`).

Report: `build/research/whole-routine-fun-80088fc0-verification.json`

## Build and inventory

- All 43 whole-routine verifiers pass against the changed candidate file.
- Run order: build, Kitchen render, inventory, reconciliation. Inventory: **1,539 / 2,385 routines verified**, 302,328 verified bytes (**36.53% of game code**), 491 assembly fallbacks (457,792 bytes).
- Kitchen render verification passes 1,536 cases; 13-input reconciliation passes at 36.53%.
- Pristine DOL SHA-1 re-checked: unchanged.

## Limits

- The build is relocatable and **not a matching DOL**. No boot or gameplay validation was performed.
- The three OS calls are intercepted, not recovered. `DecrementerExceptionHandler` and the reset function `0x801845A0` are referenced by address only.
