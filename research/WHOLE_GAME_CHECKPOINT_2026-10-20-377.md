# Whole-game checkpoint 377 — func_800B9F74 and the easy/hard split

Date: 2026-10-20  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Change

Added the complete 132-byte routine `func_800B9F74` to `research/whole_routine_candidates.cpp`. When the word at `0x8018896C` is nonzero, it takes the size from `func_800B9F2C`, allocates with `PSR_Malloc` (alignment `0x20`), stores the pointer at `0x801F7D60`, reads the halfword at `+4` of the first `func_800B65EC` result and the halfword at `+6` of the second, and calls `GXInitTexObj` on the texture object at `0x801F7D40` with format 6 and zero wrap arguments.

The first compile failed on a function-pointer signature (second parameter typed `uint32_t` where a pointer is passed); it was corrected and the verifier then passed.

## Verification

`tools/verify_whole_routine_func_800b9f74.py` passes **96 pristine-DOL comparisons**: flag values zero, one, all-ones and random; sizes 0 to 0x4000. `func_800B9F2C` returns a scripted size; `PSR_Malloc` and `func_800B65EC` (two calls) are intercepted; `GXInitTexObj` is intercepted with eight arguments compared. All five call targets are decoded from the DOL and asserted.

Report: `build/research/whole-routine-func-800b9f74-verification.json`

## Build and inventory

- All 52 whole-routine verifiers pass against the changed candidate file.
- Run order: build, Kitchen render, inventory, reconciliation. Inventory: **1,548 / 2,385 routines verified**, 303,420 verified bytes (**36.67% of game code**), 482 assembly fallbacks (456,700 bytes).
- Kitchen render verification passes 1,536 cases; 13-input reconciliation passes at 36.67%.
- Pristine DOL SHA-1 re-checked: unchanged.

## Easy first, hard later

Per the request, remaining fallbacks are being taken easiest-first. The hard ones are collected in `research/HARD_ROUTINES_LIST.md` with the reason each one is hard:

- Skipped: `func_800ACA90` (float argument reduction), `func_8008BC40` (HID0 writes and spin loop).
- Deferred: `func_800CB8E4` (DSP), `func_800B6178` (varargs), `func_800BAAA4` (stack arguments), `func_800C9198` (LR-derived `OSPanic`), `func_8007EDB8` (`r12` return), `ExternalInterruptHandler` (exception context).
- Sizing: `func_8008C36C` and `func_800CDA54` are ~32 B wrappers listed as 128 B.

## Limits

- The build is relocatable and **not a matching DOL**. No boot or gameplay validation was performed.
- `func_800B9F2C`, `PSR_Malloc`, `func_800B65EC` and `GXInitTexObj` are intercepted, not recovered.
