# Whole-game checkpoint 405 — func_8008027C device wait and cursor chunk

Date: 2026-10-20  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Change

Added the complete 160-byte routine `func_8008027C()` to `research/whole_routine_candidates.cpp`. It saves the cursor at `0x801ED384`, polls `func_8007F67C` until it returns nonzero, writes 0x1000 to `0xCC003000`, and calls `func_800800F0`. If the counter at `0x801ED388` is nonzero it decrements the counter, advances the cursor by 0x400 and uses 0x400 as the chunk. Otherwise it takes the chunk from `0x801ED38C` and clears that word. It then calls `func_8007FBFC` and `func_8007FCBC(saved cursor, chunk)`.

## Verification

`tools/verify_whole_routine_func_8008027c.py` passes **96 pristine-DOL comparisons**: 54 counter-nonzero and 42 counter-zero cases, with 1 to 3 scripted polls (zero, then nonzero). The four bl sites (0x80080298, 0x800802B4, 0x800802F8 and 0x80080304) are decoded and asserted, and the four callees are intercepted with arguments recorded. The MMIO page 0xCC000000 is mapped as plain memory on both machines, so the 0xCC003000 write is compared. The three globals, the MMIO word and the recorded calls are compared in full.

Report: `build/research/whole-routine-func-8008027c-verification.json`

## Build and inventory

- All 80 whole-routine verifiers pass against the changed candidate file.
- Run order: build, Kitchen render, inventory, reconciliation. Inventory: **1,576 / 2,385 routines verified**, 307,504 verified bytes (**37.20% of game code**), 454 assembly fallbacks (452,616 bytes).
- Kitchen render verification passes 1,536 cases; 13-input reconciliation passes at 37.20%.

## Limits

- The build is relocatable and **not a matching DOL**. No boot or gameplay validation was performed.
- The device poll is modeled only by its scripted return sequence. The real status register and the MMIO effect are not modeled; the 0xCC003000 word is plain memory.
- All four callees are intercepted, not re-executed.
