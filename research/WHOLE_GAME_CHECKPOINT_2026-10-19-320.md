# Whole-game checkpoint 320 — func_800BFC80 whole routine

Date: 2026-10-19  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Change

Added the complete 72-byte routine `func_800BFC80` to `research/whole_routine_candidates.cpp`. It is a one-shot latch on the first two words of the `0x802583F8` block: when word +4 is zero and word +0 is nonzero, it sets word +4 to 1 and calls `func_800C152C` (through its absolute address, decoded as the `bl` at `0x800BFCB4`).

## Verification

`tools/verify_whole_routine_func_800bfc80.py` passes **542 pristine-DOL comparisons**, covering zero, one, all-ones, `0x80000000`, and random values for both words. The callee ran 98 times in the original and matched in every case. Guard words, the stack pointer, and the return through LR are compared.

Report: `build/research/whole-routine-func-800bfc80-verification.json`

## Build and inventory

- Original-source build succeeds. Kitchen render verification passes 1,536 cases. 13-input reconciliation passes.
- Inventory: **1,491 / 2,385 routines verified** (was 1,490), 297,516 verified code bytes (35.91% of game code), 539 assembly fallbacks (462,604 bytes).
- The earlier three routines (`func_800BFACC`, `func_800BFC30`, `func_800BFA78`) were re-verified because they share the candidate file.

## Limits

- The build is relocatable and **not a matching DOL**. No boot or gameplay validation was performed.
- `func_800C152C` is intercepted, not recovered.
- The assignment is still in progress.

## Next work

- Continue small game routines with simple ABIs: `func_800B3FCC`, `func_800CDA08`, `func_800B6178`, `func_800BF46C`, `func_800BFC30`-style void routines.
- Deferred: `func_8007EDB8` (`r12` return), `func_800ABFD0` (MMIO not mapped by the harness), `func_800C9198` (`OSPanic` with an LR-derived argument).
