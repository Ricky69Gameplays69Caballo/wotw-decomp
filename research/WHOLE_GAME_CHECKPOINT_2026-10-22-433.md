# Whole-game checkpoint 433 — CHR_ReturnFrameConstructor

Date: 2026-10-22  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Change

Added `CHR_ReturnFrameConstructor(output, character, index, source)` (276 bytes) to `research/whole_routine_candidates.cpp`. It returns 0 when the character's table pointer (`+0x38`) is zero. Otherwise it copies the three source words into a frame, calls `CHRI_InitCharacterFrame` (0x800AF1AC), and reads the frame's float (`+8`) and signed halfwords (`+4`, `+6`). It copies table entries into the output: the first index's entry (words at `+0`, `+4`, `+8`, `+12`) into output `+0`, `+8`, `+0xC`, `+0x10`, and stores the float at `+0x20`. When the float is at least `0.01f` (0x800F79C4), the second index's entry goes to `+4`, `+0x14`, `+0x18`, `+0x1C`; otherwise `+4` is cleared. Then the character's halfword `+0x30` goes to `+0x24`, and the result is 1.

## Verification

`tools/verify_whole_routine_chr_returnframe.py` passes **96 pristine-DOL comparisons** (88 returned 1, 8 returned 0). The callee `CHRI_InitCharacterFrame` is intercepted at its decoded bl site (0x800B096C); the interception writes the fixture's first index, second index and float into the frame. The floats cover below, equal to, above and NaN relative to 0.01f. The output, the character, the table, the base array and the recorded call are compared in full. One fixture literal was invalid and one register import was missing; both were fixed and the verifier rerun.

## Build and inventory

- All 126 whole-routine verifiers pass.
- Run order: sweep, build, Kitchen render, inventory, reconciliation.
- Inventory: **1,625 / 2,387 functions verified**, 317,524 verified bytes (**38.50% of game code**), 407 assembly fallbacks (442,596 bytes).
- Kitchen render verification passes 1,536 cases; 13-input reconciliation passes at 38.50%.

## Limits

- The build is relocatable and **not a matching DOL**. No boot or gameplay validation was performed.
- `CHRI_InitCharacterFrame` is intercepted, not re-executed.
