# Whole-game checkpoint 371 — 128-byte fallback sizing check and skips

Date: 2026-10-20  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## No new routine

No routine was added or verified in this checkpoint. Three of the listed 128-byte fallbacks were examined and none was claimed.

## Finding: inventory sizes for some fallbacks overstate the routine

The inventory sizes each fallback from its global symbol to the next global symbol. Two of the listed entries are small wrappers followed by unlabeled local blocks:

- `func_8008C36C` (listed as 128 bytes): the global routine is 32 bytes (`mflr`, store, frame, `bl func_8008C0D4`, restore, `blr`). The inventory span runs through an unlabeled local block at `0x8008C38C` (about 96 bytes), which is not the same routine.
- `func_800CDA54` (listed as 128 bytes): the global routine is about 32 bytes (a flag test, a conditional `bl func_800CD4C4`, and a return). The span runs through two more unlabeled blocks at `0x800CDA84` and `0x800CDAAC`.

A whole-routine verifier for either entry would credit the whole span, which overcounts. Neither was claimed. Fixing the inventory's sizing to use each routine's real extent would correct these entries and is a separate task.

## Skipped as too hard for now

- `func_800ACA90` (128 bytes): single-precision argument reduction. It inspects the float's bit pattern, calls `func_80081760` and `func_800ACB10` with float arguments, and depends on exact single-precision comparisons and rounding.
- `func_8008BC40` (112 bytes, from checkpoint 368): HID0 writes, timebase spin and an unconditional spin loop.

## Build and inventory

- Inventory unchanged: **1,546 / 2,385 routines verified**, 303,156 verified bytes (**36.64% of game code**), 484 assembly fallbacks (456,964 bytes).
- Pristine DOL SHA-1 re-checked: unchanged.

## Limits

- The build is relocatable and **not a matching DOL**. No boot or gameplay validation was performed.
