# Whole-game checkpoint 348 — func_800B23F8 bump allocator

Date: 2026-10-19  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Change

Added the complete 112-byte routine `func_800B23F8(size, out)` to `research/whole_routine_candidates.cpp`. It is a bump allocator: it rounds `size` up to 32 bytes, takes the pointer at `0x80188668` as the base and the limit at `0x80188664`, and fails if the new pointer exceeds the limit. On failure it calls `0x800B9E08` with code `0x11` and returns 0. On success it stores the 16-bit counter at `0x8018866C` into `*out`, increments the counter, stores the new pointer, and returns the old base.

The routine was selected as the smallest non-SDK assembly fallback in the math/scene group.

## Verification

`tools/verify_whole_routine_func_800b23f8.py` passes **456 pristine-DOL comparisons**: 50 sizes (including 0, 31, 32, 33, 0xFFFFFFE0, 0xFFFFFFFF, and 0x80000000) crossed with four base pointers and varied limits and counters, plus 256 randomized cases. The error reporter `0x800B9E08` is intercepted; its code argument is compared. The return value, the 16-byte allocator global block (`0x80188664`–`0x80188674`), and the output halfword are compared in full. The call target is decoded from the DOL and asserted.

Report: `build/research/whole-routine-func-800b23f8-verification.json`

## Build and inventory

- All 29 whole-routine verifiers pass against the changed candidate file.
- Run order: build, Kitchen render, inventory, reconciliation. Inventory: **1,525 / 2,385 routines verified**, 300,824 verified bytes (**36.34% of game code**), 505 assembly fallbacks (459,296 bytes).
- Kitchen render verification passes 1,536 cases; 13-input reconciliation passes at 36.34%.
- Pristine DOL SHA-1 re-checked: unchanged.

## Limits

- The build is relocatable and **not a matching DOL**. No boot or gameplay validation was performed.
- The error reporter `0x800B9E08` is intercepted, not recovered.
- The allocator's global pointer and counter are plain memory in both executions; their use by callers is outside this claim.

## Next work

- Next small math/scene fallbacks: `func_800B2384` (116), `func_800B2570` (116), `func_800BB914` (116, frontend group), `func_8008EB28` (116).
- Still deferred: `func_8007EDB8` (`r12` return), `func_800ABFD0` (MMIO), `func_800C9198` (`OSPanic`), `func_800B6178` (varargs), `func_8008BCB0` (MMIO), `func_800BAAA4` (stack arguments), `func_800C9F28` (MMIO), `func_800CB8E4` (DSP/AI), `func_800BF25C` (needs `func_800BF4C4`), `func_8008BC40` (OS range).
- Stale older suites from checkpoint 347 remain to be re-run.
