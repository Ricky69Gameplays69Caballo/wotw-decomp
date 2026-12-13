# Whole-game checkpoint 374 — DOL pointer check of the local-routine sizing candidates

Date: 2026-10-20  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## No routine change; no totals changed

The inventory is unchanged at **1,546 / 2,385 routines verified** (36.64% of game code). `tools/build_full_game_inventory.py` was not modified.

## DOL check

Each of the 48 candidate `lbl_` blocks from checkpoint 372 was searched for its address as a big-endian 32-bit word in `baserom.dol`. A pointer stored in a data section appears this way, so a hit is evidence that the block is used as a function pointer.

- **Found as a stored pointer: 3 of 48.** `lbl_80090070` (file offset `0x2D994`), `lbl_800904FC` (`0x22564`), and `lbl_800A38BC` (`0xFFA8`).
- **No stored pointer: 45 of 48.**

## Correction to checkpoint 373

Checkpoint 373 treated the 47 address-taken blocks (materialized with `lis`/`addi`) as likely separate routines. That was too strong. `lis`/`addi` materialization also loads addresses of data labels, so it does not show a block is entered as a function. Only the 3 blocks above have direct DOL evidence of pointer use.

## Decision

The sizing rule is **not validated** for the 45 blocks without a stored pointer. The only evidence-backed split is the 3 confirmed pointers. Splitting only those three is the conservative change; it would not affect the other 45.

## Next work

1. Confirm the three blocks are entered as functions (the stored pointers should be in a callback or dispatch table; check the table's owner).
2. If confirmed, split only these three in `parse_asm_functions`, rebuild in the documented order (build, Kitchen render, inventory, reconciliation), and record the new totals.
3. Leave the other 45 blocks absorbed until a per-block check confirms them.

## Limits

- The build is relocatable and **not a matching DOL**. No boot or gameplay validation was performed.
