# Whole-game checkpoint 345 — func_8007FC4C whole routine

Date: 2026-10-19  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Change

Added the complete 112-byte routine `func_8007FC4C(uint32_t a, uint32_t b)` to `research/whole_routine_candidates.cpp`. It calls the status routine `0x8007FAE0` once, waits for `0x8007FB1C` to return a nonzero value, loops while the status is `0xFF`, calls `0x8007FAE0` again, then stores `a` to `0xCC00682C`, `b` to `0xCC006830`, `3` to `0xCC006834`, and sets bits `0xC` in `0xCC006828`.

## Verification

`tools/verify_whole_routine_func_8007fc4c.py` passes **96 pristine-DOL comparisons**. Each case scripts the status sequence (zeros, a first nonzero value, optional `0xFF` values, a final value) and randomizes `a`, `b`, and the 16-byte window at `0xCC006828`. The compared outputs are the ordered call events and the window after the routine. The `0xCC000000` page is mapped as ordinary memory in both executions. Hardware effects of these writes are not modeled. Both call-site targets are decoded from the DOL.

Report: `build/research/whole-routine-func-8007fc4c-verification.json`

## Build and inventory

- All 27 whole-routine verifiers were re-run against the changed candidate file and pass.
- Inventory: **1,522 / 2,385 routines verified** (was 1,521), 300,488 verified bytes (**36.29% of game code**), 508 assembly fallbacks (459,632 bytes).
- Original-source build succeeds (`build/original-build/original_recovered_all.o`, SHA-256 `FDBAF9EC…4A95920`).
- Kitchen render verification passes 1,536 cases. 13-input reconciliation passes (verified 36.29%, remaining 63.71%).
- An earlier inventory run in this session printed 1,521 verified / 299,504 bytes. A second run of the same script gave 1,522 / 300,488, which matches checkpoint 344 plus the 112 bytes of this routine. The first figure was not reproduced and is treated as a stale read.
- Pristine DOL SHA-1 re-checked: unchanged.

## Limits

- The build is relocatable and **not a matching DOL**. No boot or gameplay validation was performed.
- The MMIO page `0xCC000000` is modeled as plain memory; the hardware effect of the register writes is not verified.
- `func_8007FC4C` is recorded with `matching: nonmatching_verified`.

## Next work

- Remaining 112-byte group: `func_80080824` (MMIO `0xCC006828`, now a close relative of the verified `func_8007FC4C` window), `func_8008E980`. `func_8008BC40` is in the OS range.
- Still deferred: `func_8007EDB8` (`r12` return), `func_800ABFD0` (MMIO), `func_800C9198` (`OSPanic`), `func_800B6178` (varargs), `func_8008BCB0` (MMIO), `func_800BAAA4` (stack arguments), `func_800C9F28` (MMIO), `func_800CB8E4` (DSP/AI), `func_800BF25C` (needs `func_800BF4C4`).
