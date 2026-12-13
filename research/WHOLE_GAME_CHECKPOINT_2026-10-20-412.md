# Whole-game checkpoint 412 — DummyLen tick-seeded generator; func_800BBD28 deferred

Date: 2026-10-20  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Deferred

`func_800BBD28` (196 bytes), a `GXSetFog` wrapper, reads a GX color from the stack word at `r1+0xC` on its flag-zero path. The routine never writes that word, so the value is uninitialized and a C candidate has no defined value to reproduce. It is recorded in `research/HARD_ROUTINES_LIST.md`; the flag-set path is well defined and could be verified separately if a split is wanted.

## Change

Added the complete 196-byte routine `DummyLen()` to `research/whole_routine_candidates.cpp`. It seeds the state word at `0x80259638` from `OSGetTick` and applies the step `state * 0x41C64E6D + 0x3039`. The value is `((state >> 16) & 0x1F) + 1`. While the value is below 4 and fewer than ten retries have run, it sets the state to `OSGetTick()` shifted left by a shift cycling 1 to 16, and applies the step again. It returns the value, or 4 when the value is below 4.

## Verification

`tools/verify_whole_routine_dummylen.py` passes **96 pristine-DOL comparisons** with eleven scripted tick values per case (random, and half with the low 16 bits cleared) and a random initial state. The returned value produced 28 distinct results. `OSGetTick` (0x8008E860) is intercepted at its decoded bl sites (0x800A292C and 0x800A295C). The tick count, the returned value and the state word are compared.

Report: `build/research/whole-routine-dummylen-verification.json`

## Build and inventory

- All 88 whole-routine verifiers pass against the changed candidate file.
- Run order: build, Kitchen render, inventory, reconciliation. Inventory: **1,584 / 2,385 routines verified**, 308,932 verified bytes (**37.39% of game code**), 446 assembly fallbacks (451,188 bytes).
- Kitchen render verification passes 1,536 cases; 13-input reconciliation passes at 37.39%.

## Limits

- The build is relocatable and **not a matching DOL**. No boot or gameplay validation was performed.
- The tick is an external input. The verifier checks the generator against scripted ticks; a real-time tick is not modelled.
