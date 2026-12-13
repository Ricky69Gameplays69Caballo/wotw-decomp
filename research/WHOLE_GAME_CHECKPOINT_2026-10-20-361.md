# Whole-game checkpoint 361 — func_800ABFD0 block clear and MMIO zero

Date: 2026-10-20  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Change

Added the complete 64-byte routine `func_800ABFD0` to `research/whole_routine_candidates.cpp`. It clears the 24-byte block at `0x801F01C0` with the SDK `memset` (`0x80082874`), then writes zero to the MMIO words at `0xCC006828` and `0xCC00643C`.

## Verification

`tools/verify_whole_routine_func_800abfd0.py` passes **64 pristine-DOL comparisons** with random block and MMIO contents. The SDK `memset` runs from the DOL in both executions. The hardware page `0xCC000000` is mapped as ordinary memory; the two MMIO words are compared as memory effects only, and their hardware behavior is not modeled. The block (plus 8 bytes after it) and both MMIO words are compared in full. The `memset` call target is decoded from the DOL and asserted.

Report: `build/research/whole-routine-func-800abfd0-verification.json`

## Build and inventory

- All 41 whole-routine verifiers pass against the changed candidate file.
- Run order: build, Kitchen render, inventory, reconciliation. Inventory: **1,537 / 2,385 routines verified**, 302,168 verified bytes (**36.51% of game code**), 493 assembly fallbacks (457,952 bytes).
- Kitchen render verification passes 1,536 cases; 13-input reconciliation passes at 36.51%.
- Pristine DOL SHA-1 re-checked: unchanged.

## Limits

- The build is relocatable and **not a matching DOL**. No boot or gameplay validation was performed.
- MMIO hardware effects are not modeled; the words are checked as memory only.

## Process note

Checkpoint 360 was first written to a mistyped directory (`2026-10-8`). It was moved into the workspace's `research/` folder, the stray folder was removed, and the status-file entries were confirmed to point at the correct files.
