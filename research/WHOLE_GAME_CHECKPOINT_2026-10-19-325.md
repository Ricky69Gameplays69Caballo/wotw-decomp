# Whole-game checkpoint 325 — func_800C95CC and func_800C9624 whole routines

Date: 2026-10-19  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Change

Added two complete 88-byte routines to `research/whole_routine_candidates.cpp`:

- `func_800C95CC(out, a, b, c)`: clears the small-data word at `0x80259F48`, calls `func_800C78D8(a, b, c)`. If the result is -1 and the word is nonzero afterward, stores the word to `*out`.
- `func_800C9624(out, a, b, c)`: the same with `func_800C7868`.

## Verification

`tools/verify_whole_routine_func_800c95.py` passes **320 pristine-DOL comparisons** (160 per routine). Each compares the output word, the small-data word, and the callee's recorded arguments and event sequence. The callee's return status and its possible update of the small-data word are both controlled by the verifier. Both callee call sites are decoded from the DOL and asserted, and the small-data offset is decoded from the instruction and used to align `r13`.

The candidate uses the absolute address `0x80259F48`, so the same `r13` alignment assumption as checkpoint 324's SDA note applies: the running game must have `r13` set to the value the verifier uses.

Report: `build/research/whole-routine-func-800c95-verification.json` (both names, suite `whole_routine`).

## Build and inventory

- Inventory: **1,498 / 2,385 routines verified** (was 1,496), 298,096 verified bytes (35.98% of game code), 532 assembly fallbacks (462,024 bytes).
- Original-source build succeeds. Kitchen render verification passes 1,536 cases. 13-input reconciliation passes.
- All nine whole routines in `whole_routine_candidates.cpp` were re-verified after the shared file changed.

## Limits

- The build is relocatable and **not a matching DOL**. No boot or gameplay validation was performed.
- `func_800C78D8` and `func_800C7868` are intercepted, not recovered.
- The assignment is still in progress.

## Next work

- Other small leaves in the fallback list: `func_800C9F28` (88 bytes), `func_800CB8E4` (88), `func_800C16DC` (88), `func_800BB988` (92), `func_800C27AC` (92, already intercepted here and in `func_800BF46C`), `func_800BF25C` (92).
- Deferred: `func_8007EDB8` (`r12` return), `func_800ABFD0` (MMIO), `func_800C9198` (`OSPanic`), `func_800B6178` (varargs), `func_8008BCB0` (MMIO at `0xCC002000`), `func_800BAAA4` (stack arguments).
