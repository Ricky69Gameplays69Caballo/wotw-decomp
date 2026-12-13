# Whole-game checkpoint 337 — func_800B28F4 and func_800B5A90 whole routines

Date: 2026-10-19  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Change

- `func_800B28F4` (100 bytes): reads the count at `0x801888EC`, allocates `count*8` bytes with `PSR_Malloc` (0x800B9E80, alignment 0x10, flags 0) and stores the pointer at `0x801886A8`. It re-reads the count and allocates `count*4` bytes the same way, storing the pointer at `0x801886AC`.
- `func_800B5A90` (100 bytes): clears the word at `0x80188734`, allocates `count*0xF8` bytes (alignment 0x20) from the count at `0x801888D0`, stores the pointer at `0x80188738`, re-reads the count, then clears `count*0xF8` bytes at the pointer with the SDK `memset` (0x80082874).

## Verification

`tools/verify_whole_routine_func_800b28f4.py` passes **64 pristine-DOL comparisons** (32 per routine). Counts 0 through 3 are each run with eight random memory images of the global windows. `PSR_Malloc` is intercepted; its three arguments are recorded and its return is a controlled pointer into a mapped arena. `memset` runs from the DOL in both executions. Each run compares the ordered allocation events, the global windows (including the count words and the pointer slots), and the full arena.

Report: `build/research/whole-routine-func-800b28f4-verification.json` (both names, suite `whole_routine`)

An earlier draft had the pointer global for `func_800B5A90` at the wrong address (`0x80187738`, from a subtraction error). The verifier's window comparison caught it; the candidate now uses `0x80188738`.

## Build and inventory

- Inventory: **1,513 / 2,385 routines verified** (was 1,511), 299,524 verified bytes (**36.17% of game code**), 517 assembly fallbacks (460,596 bytes).
- Original-source build succeeds. Kitchen render verification passes 1,536 cases. 13-input reconciliation passes.
- All twenty whole routines in the shared candidate file were re-verified.

## Limits

- The build is relocatable and **not a matching DOL**. No boot or gameplay validation was performed.
- `PSR_Malloc` is intercepted, not recovered. `memset` is executed from the DOL.
- The assignment is still in progress.

## Next work

- Candidates from the size list: `func_800AE1CC` (100; calls `func_800C6FC8` and `func_800ACF24`).
- Still deferred: `func_8007EDB8` (`r12` return), `func_800ABFD0` (MMIO), `func_800C9198` (`OSPanic`), `func_800B6178` (varargs), `func_8008BCB0` (MMIO), `func_800BAAA4` (stack arguments), `func_800C9F28` (MMIO), `func_800CB8E4` (DSP/AI), `func_800BF25C` (needs `func_800BF4C4`).
