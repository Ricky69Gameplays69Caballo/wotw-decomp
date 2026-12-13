# Whole-game checkpoint 408 — func_800B8248 texture copy setup through GX

Date: 2026-10-20  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Change

Added the complete 156-byte routine `func_800B8248()` to `research/whole_routine_candidates.cpp`. When the gate `func_800B7F84` returns nonzero, it issues `GXSetCopyFilter(0,0,0,0)`, `GXSetTexCopySrc(0,0,0x280,0x1E0)`, `GXSetTexCopyDst(0x140,0xF0,4,1)`, `GXCopyTex(word at 0x801887F0, byte at 0x801F7A83)` and `GXPixModeSync()`. It then takes the record from `func_800B65EC` and calls `GXSetCopyFilter(byte at record+0x19, record+0x1A, 1, record+0x32)` and `GXInvalidateTexAll()`.

## Verification

`tools/verify_whole_routine_func_800b8248.py` passes **96 pristine-DOL comparisons**: 23 with the gate off and 73 with it on. Every call site is decoded from the DOL and asserted: the gate (0x800B8254), `func_800B65EC` (0x800B82B4), and the six GX calls at 0x800B8270, 0x800B82CC, 0x800B8284, 0x800B8298, 0x800B82AC, 0x800B82B0 and 0x800B82D0. The GX routines are SDK functions at 0x800A6684 (GXSetCopyFilter), 0x800A60AC (GXSetTexCopySrc), 0x800A615C (GXSetTexCopyDst), 0x800A6A08 (GXCopyTex), 0x800A5964 (GXPixModeSync) and 0x800A7B34 (GXInvalidateTexAll), all intercepted. `GXCopyTex` is compared with the two arguments the original passes. The ordered calls, both globals and the record are compared in full.

Report: `build/research/whole-routine-func-800b8248-verification.json`

## Build and inventory

- All 83 whole-routine verifiers pass against the changed candidate file.
- Run order: build, Kitchen render, inventory, reconciliation. Inventory: **1,579 / 2,385 routines verified**, 307,992 verified bytes (**37.27% of game code**), 451 assembly fallbacks (452,128 bytes).
- Kitchen render verification passes 1,536 cases; 13-input reconciliation passes at 37.27%.

## Limits

- The build is relocatable and **not a matching DOL**. No boot or gameplay validation was performed.
- The GX routines are intercepted, not recovered. The verifier checks the sequence and arguments of the calls, not the hardware copy they request.
