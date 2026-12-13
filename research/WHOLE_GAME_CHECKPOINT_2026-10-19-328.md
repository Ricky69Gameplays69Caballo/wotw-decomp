# Whole-game checkpoint 328 — func_800CCB28 whole routine

Date: 2026-10-19  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Change

Added the complete 92-byte routine `func_800CCB28` to `research/whole_routine_candidates.cpp`. With interrupts disabled, it stores the argument's low halfword to `object+0x146`, sets bit `0x4` in the word at `object+0x1C`, and sets the word at `object+0x20` to 1 when that halfword is zero. It then restores the interrupt state.

## Verification

`tools/verify_whole_routine_func_800cca.py` now covers three routines and passes **852 pristine-DOL comparisons** (280 per object routine, plus the 292-case total for the interrupt routines in the report). Each run compares the full 0x200-byte object block and the interrupt event sequence, with `OSRestoreInterrupts` checked against the `OSDisableInterrupts` return value. Values include the zero-halfword case that sets `+0x20`.

Report: `build/research/whole-routine-func-800cca-verification.json` (all three names, suite `whole_routine`).

## Build and inventory

- Inventory: **1,502 / 2,385 routines verified** (was 1,501), 298,460 verified bytes (**36.03% of game code**), 528 assembly fallbacks (461,660 bytes).
- Original-source build succeeds. Kitchen render verification passes 1,536 cases. 13-input reconciliation passes.
- All twelve whole routines in the shared candidate file were re-verified.

## Limits

- The build is relocatable and **not a matching DOL**. No boot or gameplay validation was performed.
- `OSDisableInterrupts` and `OSRestoreInterrupts` are intercepted, not recovered.
- The assignment is still in progress.

## Next work

- Small leaves in the fallback list: `func_800CCF84` (108), `func_800CD99C` (108), `func_800BBFE0` (96), `func_800C5A8C` (96).
- Deferred: `func_8007EDB8` (`r12` return), `func_800ABFD0` (MMIO), `func_800C9198` (`OSPanic`), `func_800B6178` (varargs), `func_8008BCB0` (MMIO), `func_800BAAA4` (stack arguments), `func_800C9F28` (MMIO), `func_800CB8E4` (DSP/AI), `func_800BF25C` (needs `func_800BF4C4`).
