# Whole-game checkpoint 407 — func_800C1BCC object setup; func_800816B4 deferred

Date: 2026-10-20  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Deferred

`func_800816B4` (172 bytes) is a single-precision sine approximation. It uses fused `fmadds`/`fmsubs` polynomial steps whose rounding depends on the compiled fused-multiply-add form, and an `fctiwz` range check that selects its branch. Exact matching needs a verified fused single-precision model first, so it is recorded in `research/HARD_ROUTINES_LIST.md` with the other float-rounding cases (`func_800ACA90`) instead of being approximated.

## Change

Added the complete 160-byte routine `func_800C1BCC()` to `research/whole_routine_candidates.cpp`, the setup counterpart of `func_800C1C6C`. It sets the flag at `0x8025975C` to 1. For each of the two objects named by the words at `0x80204A24` and `0x80204A28`, when the object is nonzero it calls `func_800CFDF8(object + 8)`, then when the word at `object+4` is nonzero it calls `func_800CCB28(inner, 1)`. It finally sets the word at `0x8020497C` to 1.

## Verification

`tools/verify_whole_routine_func_800c1bcc.py` passes **96 pristine-DOL comparisons**. Object pointers and inner pointers are each null or valid, in random combinations. `func_800CFDF8` and `func_800CCB28` are intercepted at the four DOL call sites (0x800C1BFC, 0x800C1C30, 0x800C1C14 and 0x800C1C48), decoded and asserted, and their arguments are recorded in order. The flag, the 0x80204960 block, the 0x8020497C word and the 0x400-byte object block are compared in full.

Report: `build/research/whole-routine-func-800c1bcc-verification.json`

## Build and inventory

- All 82 whole-routine verifiers pass against the changed candidate file.
- Run order: build, Kitchen render, inventory, reconciliation. Inventory: **1,578 / 2,385 routines verified**, 307,836 verified bytes (**37.25% of game code**), 452 assembly fallbacks (452,284 bytes).
- Kitchen render verification passes 1,536 cases; 13-input reconciliation passes at 37.25%.

## Limits

- The build is relocatable and **not a matching DOL**. No boot or gameplay validation was performed.
- Both callees are intercepted, not re-executed.
