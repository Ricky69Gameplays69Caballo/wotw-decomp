# Whole-game checkpoint 384 — func_800C198C memset, flush, lookup and ARQ post

Date: 2026-10-20  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Change

Added the complete 132-byte routine `func_800C198C(argument1, argument2, argument3)` to `research/whole_routine_candidates.cpp`. It clears `argument3` bytes at `argument1` with the SDK `memset`, flushes that range with `DCFlushRange`, calls `func_800C0DE8(argument1, argument3)` and `func_800C0D88()`, and uses the returned index to select a 32-byte entry at `0x80204534`. It then posts an `ARQPostRequest` with that entry, zeros for three arguments, and `argument1`, `argument2`, `argument3` and zero in the last four positions.

## Verification

`tools/verify_whole_routine_func_800c198c.py` passes **96 pristine-DOL comparisons**: lengths 0 to 0x7F and lookup indices 0 to 63, with random buffer contents. The SDK `memset` runs from the DOL. `DCFlushRange`, `func_800C0DE8`, `func_800C0D88` (scripted index) and `ARQPostRequest` are intercepted with their ordered calls and arguments compared. The argument buffer is compared in full. All five call targets are decoded from the DOL and asserted.

Two first-attempt errors were caught by the verifier and corrected: the `ARQPostRequest` address (`0x8009B594`) was not in the candidate's name list, and the `memset` call site was given as the `mr` instruction at `0x800C19BC` instead of the `bl` at `0x800C19AC`.

Report: `build/research/whole-routine-func-800c198c-verification.json`

## Build and inventory

- All 59 whole-routine verifiers pass against the changed candidate file.
- Run order: build, Kitchen render, inventory, reconciliation. Inventory: **1,555 / 2,385 routines verified**, 304,408 verified bytes (**36.80% of game code**), 475 assembly fallbacks (455,712 bytes).
- Kitchen render verification passes 1,536 cases; 13-input reconciliation passes at 36.80%.
- Pristine DOL SHA-1 re-checked: unchanged.

## Limits

- The build is relocatable and **not a matching DOL**. No boot or gameplay validation was performed.
- Cache and ARQ hardware effects are not modeled; the ARQ request is checked as an argument record only.
- The fallback ranking used earlier mislabelled this routine as a leaf: it does make calls. The ranking tool is still unreliable for some routines and should not be used to pick the order without checking each one.
