# Whole-game checkpoint 400 — func_800C9350 strchr-style scan

Date: 2026-10-20  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Selection

The smallest remaining game-code fallbacks start at 156 bytes. SDK-named fallbacks (`__*`, `OS*`, `DB*`, `DSP*`, `GX*`, `DC*`, `sce*`) are excluded because the hard-routine notes track them separately. Among the 156-byte routines, `func_800C9350` and `func_8008DFB0` make no `bl` calls; `func_800C9350` was taken first.

## Change

Added the complete 156-byte routine `func_800C9350(argument1, argument2)` to `research/whole_routine_candidates.cpp`. It is a `strchr`-style scan: it takes the low byte of argument2, and when the string at argument1 is 4-byte aligned it tests words with the classic zero-byte and matching-byte masks, falling back to a bytewise scan from the word's start. It returns the address of the first byte equal to the target (the terminating zero when the target is zero), or 0.

## Verification

`tools/verify_whole_routine_func_800c9350.py` passes **96 pristine-DOL comparisons**. Strings are placed at eight offsets (all four alignments, with and without a word boundary nearby), with random terminator and target positions, zero targets, and random high bits in argument2. The routine makes no calls, so nothing is intercepted. The return value and the 64-byte buffer are compared in full.

Report: `build/research/whole-routine-func-800c9350-verification.json`

## Build and inventory

- All 75 whole-routine verifiers pass against the changed candidate file.
- Run order: build, Kitchen render, inventory, reconciliation. Inventory: **1,571 / 2,385 routines verified**, 306,704 verified bytes (**37.10% of game code**), 459 assembly fallbacks (453,416 bytes).
- Kitchen render verification passes 1,536 cases; 13-input reconciliation passes at 37.10%.

## Limits

- The build is relocatable and **not a matching DOL**. No boot or gameplay validation was performed.
- The verifier checks the candidate against the original's behavior on fixture strings; it does not model the game's own callers.
