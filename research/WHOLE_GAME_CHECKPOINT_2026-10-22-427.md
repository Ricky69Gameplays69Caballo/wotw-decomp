# Whole-game checkpoint 427 — func_800BB360 gated record copy; FPU context routines to the hard list

Date: 2026-10-22  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Changes

1. **`func_800BB360`** (260 bytes): when the gate at `0x80188978` is nonzero, walks the count at `0x801F7D64+0x28` of 0xE8-byte records (base at `+0x10`). Records whose `+0xE0` is `0x0000FFFF` are skipped. Each other record has 64 bytes copied from `+0x9C` to `+0x10`, then `PSR_ClipAndAddObjectToRenderList` (0x800B8B68) is called with the word at `+0xE4`. The count and base are reloaded on every iteration, as the original does. 96 comparisons pass (22 gate off, 74 on).
2. **Hard list:** `func_8007EB64` (FPU context restore) and `func_8007EC8C` (FPU context save). They need paired-single (`psq_l`) and FPSCR modelling, the same kind of context-frame work as `ExternalInterruptHandler`.

## Build and inventory

- All 121 whole-routine verifiers pass against the current candidate file.
- Run order: sweep, build, Kitchen render, inventory, reconciliation.
- Inventory: **1,620 / 2,387 functions verified**, 316,172 verified bytes (**38.33% of game code**), 412 assembly fallbacks (443,948 bytes).
- Kitchen render verification passes 1,536 cases; 13-input reconciliation passes at 38.33%.

## Next

- `func_8009E8C0` (280 bytes): a CARD block chain routine (returns -3, -9, -6 on error paths) that works on 0x110-byte CARD blocks with halfword arrays and calls `func_8009EA74`. It is partly read (up to `0x8009E9B8`); the tail (`0x8009E9B8`–`0x8009E9CC`) still needs reading before a candidate is written.
- Re-rank after that.

## Limits

- The build is relocatable and **not a matching DOL**. No boot or gameplay validation was performed.
- The game is not fully decompiled: about 412 fallbacks remain, and hard items are still open.
