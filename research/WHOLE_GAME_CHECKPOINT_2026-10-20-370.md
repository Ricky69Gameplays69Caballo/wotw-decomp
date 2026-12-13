# Whole-game checkpoint 370 — func_800ABE58 guarded interrupt-protected MMIO update

Date: 2026-10-20  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Change

Added the complete 128-byte routine `func_800ABE58(argument)` to `research/whole_routine_candidates.cpp`. With interrupts disabled, it reads the object pointer at `0x802596A8` (through `r13`). If the object's word at `+0xC` has bit `0x4` set, it restores the interrupt state and returns 0. Otherwise it sets bit `0x4`, writes `(argument << 4) | 0x80` into the MMIO word at `0xCC006828` keeping only its `0x405` bits, restores the interrupt state, and returns 1.

## Verification

`tools/verify_whole_routine_func_800abe58.py` passes **96 pristine-DOL comparisons**: argument values including 0, 1, 0x1F and all-ones; object flag words with bit `0x4` set and clear; random MMIO and disable values. `OSDisableInterrupts` (`0x8008B060`) returns a scripted value; `OSRestoreInterrupts` (`0x8008B088`, two sites) is intercepted with its argument compared. The object block, the MMIO word and the event order are compared. The `r13` base is `0x802613A0`. All call targets are decoded from the DOL and asserted.

Report: `build/research/whole-routine-func-800abe58-verification.json`

## Build and inventory

- All 50 whole-routine verifiers pass against the changed candidate file.
- Run order: build, Kitchen render, inventory, reconciliation. Inventory: **1,546 / 2,385 routines verified**, 303,156 verified bytes (**36.64% of game code**), 484 assembly fallbacks (456,964 bytes).
- Kitchen render verification passes 1,536 cases; 13-input reconciliation passes at 36.64%.
- Pristine DOL SHA-1 re-checked: unchanged.

## Limits

- The build is relocatable and **not a matching DOL**. No boot or gameplay validation was performed.
- The MMIO word at `0xCC006828` is checked as memory only; its hardware effect is not modeled.
