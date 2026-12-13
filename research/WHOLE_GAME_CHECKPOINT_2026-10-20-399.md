# Whole-game checkpoint 399 — L2GlobalInvalidate

Date: 2026-10-20  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Change

Added the complete 152-byte routine `L2GlobalInvalidate(void)` to `research/whole_routine_candidates.cpp`. It issues `sync`, reads the L2 control register (`PPCMfl2cr`, 0x800883E0), clears its top bit and writes it back (`PPCMtl2cr`, 0x800883E8). It then sets 0x00200000, waits while the busy bit (0x1) stays set, clears 0x00200000, and waits again, calling `DBPrintf` (0x800928AC) with the string at 0x80184BB0 while the busy bit is still set.

## Verification

`tools/verify_whole_routine_l2globalinvalidate.py` passes **96 pristine-DOL comparisons**. The control register is scripted: 0 to 6 random reads with random busy bits, then zero, so both busy-wait loops terminate. Every register write, read and debug print is recorded in order and compared. All eight DOL call sites are decoded and asserted.

Report: `build/research/whole-routine-l2globalinvalidate-verification.json`

## Build and inventory

- All 74 whole-routine verifiers pass against the changed candidate file.
- Run order: build, Kitchen render, inventory, reconciliation. Inventory: **1,570 / 2,385 routines verified**, 306,548 verified bytes (**37.08% of game code**), 460 assembly fallbacks (453,572 bytes).
- Kitchen render verification passes 1,536 cases; 13-input reconciliation passes at 37.08%.

## Limits

- The build is relocatable and **not a matching DOL**. No boot or gameplay validation was performed.
- Hardware is modeled only as the scripted control-register sequence. The `sync` instructions are emitted as inline assembly and are not modeled in the harness. The real busy bit and cache state are not modeled; a correct match depends on hardware behavior that this test cannot observe.
- This is a hardware-facing routine, so it belongs with the device-polling group in `research/HARD_ROUTINES_LIST.md` for any future work that depends on cache state.
