# Whole-game checkpoint 373 — validation of the local-routine sizing rule

Date: 2026-10-20  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## No routine change; no totals changed

The inventory is unchanged at **1,546 / 2,385 routines verified** (36.64% of game code). `tools/build_full_game_inventory.py` was not modified.

## Validation of the candidate rule (checkpoint 372)

Checkpoint 372 proposed that a `lbl_` block beginning with `mflr` directly after a `blr` starts a separate routine. There are 48 such blocks in `asm/**/*.s`. None is the target of a `bl` instruction, so the direct-call check alone could not confirm the rule.

Each block was then classified by how the assembly references it:

- **Address-taken (47 of 48):** the label appears in a `lis`/`addi` `@ha`/`@l` pair or a `.long` table entry. This is how a function pointer (for example a callback) is materialized, which supports the block being a separate routine.
- **Branch-only (1 of 48):** the label appears only in internal `b`/`bc` instructions, so it is probably part of its enclosing routine and should not be split.
- **Unreferenced (0 of 48).**

Taking the classification as the evidence, 47 of the 48 blocks look like separate routines. The rule should be refined to split only address-taken blocks, which excludes the branch-only one.

## Caveat

Address materialization shows that a block's address is used. It does not prove the block is entered as a function. Confirming that requires the DOL to call or jump through that address, which is a per-block check and has not been done.

## Next work

1. Refine the rule to split only address-taken `mflr`-prologue blocks.
2. Apply it in `parse_asm_functions`, then rebuild in the documented order (build, Kitchen render, inventory, reconciliation).
3. Record the new totals as a separate checkpoint. Expect the remaining-bytes figures to fall for the affected fallbacks; no verified routine count changes.

## Limits

- The build is relocatable and **not a matching DOL**. No boot or gameplay validation was performed.
