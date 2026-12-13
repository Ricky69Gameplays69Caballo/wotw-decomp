# Whole-game checkpoint 415 — func_800B9BD0 GX clear and copy-out

Date: 2026-10-20  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Change

Added the complete 196-byte routine `func_800B9BD0()` to `research/whole_routine_candidates.cpp`. It calls `GXSetAlphaUpdate(1)`, copies the bytes at `0x801F7A88`, `0x801F7A89` and `0x801F7A8A` into `0x8018875C`, `0x8018875D` and `0x8018875E`, and passes the word at `0x8018875C` (through a stack copy, as the original does) with `0x00FFFFFF` to `GXSetCopyClear`. It then calls the gate `func_800B7F84`; when the gate is zero it passes the low byte of the word at `0x801F7A80`, otherwise 0. It calls `GXCopyDisp` with the word at `0x8018876C` and that byte, stores `0x80188768` at `0x8018876C` when the word there equals `0x80188764` (or `0x80188764` otherwise), then calls `GXDrawDone` and `func_800B19B8`.

## Verification

`tools/verify_whole_routine_func_800b9bd0.py` passes **96 pristine-DOL comparisons**: 36 with the gate zero and 60 with it nonzero. The six bl sites are decoded from the DOL and asserted (0x800B9BE4, 0x800B9C24, 0x800B9C28, 0x800B9C4C, 0x800B9C78 and 0x800B9C7C). Every callee is intercepted. The clear color is passed by stack address, so the interception records the contents of the copied word rather than the address, which differs between the two machines. The two global blocks and the recorded calls are compared in full.

Report: `build/research/whole-routine-func-800b9bd0-verification.json`

## Build and inventory

- All 91 whole-routine verifiers pass against the changed candidate file.
- Run order: build, Kitchen render, inventory, reconciliation. Inventory: **1,587 / 2,385 routines verified**, 309,512 verified bytes (**37.46% of game code**), 443 assembly fallbacks (450,608 bytes).
- Kitchen render verification passes 1,536 cases; 13-input reconciliation passes at 37.46%.

## Limits

- The build is relocatable and **not a matching DOL**. No boot or gameplay validation was performed.
- The GX calls are intercepted, not re-executed; the copy and clear hardware effects are not modelled.
- The clear color is passed as a stack address, as the original does. This matches the original's calling convention, but it is an unusual use of `GXSetCopyClear`; that is recorded here as a finding about the original, not a fix.
