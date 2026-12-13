# Whole-game checkpoint 365 — InquiryCallback drive-info flag store

Date: 2026-10-20  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Change

Added the complete 60-byte routine `InquiryCallback(unused, argument2)` to `research/whole_routine_candidates.cpp`. When the word at `argument2+0xC` is zero, it stores the halfword `DriveInfo+2` (at `0x801ED602`, with `DriveInfo` at `0x801ED600`) with bit `0x8000` set to `0x800030E6`. Otherwise it stores 1 to `0x800030E6`. The first argument is unused.

## Verification

`tools/verify_whole_routine_inquirycallback.py` passes **96 pristine-DOL comparisons**: zero, one, all-ones and random words at `+0xC`, with random DriveInfo and flag contents. The routine makes no calls. The structure, the DriveInfo halfword and the flag halfword are compared in full.

Report: `build/research/whole-routine-inquirycallback-verification.json`

## Build and inventory

- All 45 whole-routine verifiers pass against the changed candidate file.
- Run order: build, Kitchen render, inventory, reconciliation. Inventory: **1,541 / 2,385 routines verified**, 302,476 verified bytes (**36.55% of game code**), 489 assembly fallbacks (457,644 bytes).
- Kitchen render verification passes 1,536 cases; 13-input reconciliation passes at 36.55%.
- Pristine DOL SHA-1 re-checked: unchanged.

## Limits

- The build is relocatable and **not a matching DOL**. No boot or gameplay validation was performed.
- The address of `DriveInfo` (`0x801ED600`) is derived from the `lis`/`addi` pair; its contents are not verified beyond the halfword read.
