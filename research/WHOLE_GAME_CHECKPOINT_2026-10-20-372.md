# Whole-game checkpoint 372 — inventory sizing rule measurement

Date: 2026-10-20  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## No new routine; no totals changed

This checkpoint measures a proposed sizing rule for the inventory. Nothing in `tools/build_full_game_inventory.py` was modified, and the inventory is unchanged at **1,546 / 2,385 routines verified** (36.64% of game code).

## Measurement

The inventory's `parse_asm_functions` ends each routine at the next `.global` or `func_` label. Local blocks labeled `lbl_` are therefore absorbed into the preceding routine's size.

A candidate rule is: a `lbl_` block whose first instruction is `mflr` (`7C 08 02 A6`) and which directly follows a `blr` (`4E 80 00 20`) begins a new routine. A scan of all `asm/**/*.s` files finds **48** such local blocks. The first examples are in `text_0x80079644.s`: `lbl_8007D1A8`, `lbl_8007F454`, `lbl_8007FA60`, `lbl_8008B920`, `lbl_8008BFE0`, `lbl_8008C38C`, `lbl_8008D728`, `lbl_8008FD90`.

The `mflr` check is a heuristic. A block that starts with `mflr` after a `blr` is probably a separate routine, but a local block can also be an ordinary branch target inside a routine. The rule has not been validated against the real function boundaries.

## Consequence

Applying the rule would split those 48 blocks out of their preceding routines. That lowers the fallback byte totals for the affected entries (for example `func_8008C36C` and `func_800CDA54`, whose inventory spans run through such blocks). It does not add verified routines.

## Next work

1. Validate the rule: for a sample of the 48 blocks, check the DOL for a `bl` or `b` into the block from elsewhere and confirm the block is entered as a function.
2. If validated, apply it in `parse_asm_functions`, rebuild in the documented order (build, Kitchen render, inventory, reconciliation), and record the new totals as a separate checkpoint.

## Limits

- The build is relocatable and **not a matching DOL**. No boot or gameplay validation was performed.
