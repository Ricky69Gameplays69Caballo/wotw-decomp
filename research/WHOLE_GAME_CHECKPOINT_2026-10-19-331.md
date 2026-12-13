# Whole-game checkpoint 331 — func_800BBFE0 recursive range routine

Date: 2026-10-19  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Change

Added the complete 96-byte routine `func_800BBFE0` to `research/whole_routine_candidates.cpp`. It is a recursive range routine. It returns when `low >= high` (signed). Otherwise it calls the partition `func_800BCD94` (0x800BCD94) with `(low, high)`, stores the result to the word at `0x801F92A4`, recurses on `(low, pivot - 1)`, then recurses on `(word + 1, high)`, reading the word again after the first recursion.

## Verification

`tools/verify_whole_routine_func_800bbfe0.py` passes **260 pristine-DOL comparisons**. The recursion runs in both the DOL and the candidate. The partition is intercepted at its call boundary: the verifier records each `(low, high)` pair and returns a deterministic pivot inside the range, so the recursion terminates. Each run compares the complete sequence of partition calls and the final word at `0x801F92A4`. The call site is decoded from the DOL and asserted. The ranges include empty, single-element, negative, and reversed cases, with several seeds.

Report: `build/research/whole-routine-func-800bbfe0-verification.json`

The partition `func_800BCD94` is a verified routine elsewhere in the inventory. It is intercepted here, so this claim covers only the recursion and the global handling.

## Build and inventory

- Inventory: **1,505 / 2,385 routines verified** (was 1,504), 298,772 verified bytes (**36.07% of game code**), 525 assembly fallbacks (461,348 bytes).
- Original-source build succeeds. Kitchen render verification passes 1,536 cases. 13-input reconciliation passes.
- All whole routines in the shared candidate file were re-verified.

## Limits

- The build is relocatable and **not a matching DOL**. No boot or gameplay validation was performed.
- The partition is intercepted, not executed from the DOL, so the pivot values used in verification are deterministic stand-ins.
- The assignment is still in progress.

## Next work

- Small leaves: `func_800C5A8C` (96).
- Deferred: `func_8007EDB8` (`r12` return), `func_800ABFD0` (MMIO), `func_800C9198` (`OSPanic`), `func_800B6178` (varargs), `func_8008BCB0` (MMIO), `func_800BAAA4` (stack arguments), `func_800C9F28` (MMIO), `func_800CB8E4` (DSP/AI), `func_800BF25C` (needs `func_800BF4C4`).
