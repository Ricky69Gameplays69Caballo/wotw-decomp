# Whole-game checkpoint 346 — func_80080824 whole routine

Date: 2026-10-19  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Change

Added the complete 112-byte routine `func_80080824` to `research/whole_routine_candidates.cpp`. It disables interrupts (`0x8008B060`), installs `0x800806E8` as the handler for interrupt `0x10` (`0x8008B0AC`), unmasks `0x8000` (`0x8008B4B0`), sets bit `0x8` and clears bit `0x4` of the word at `0xCC006828` (the rlwinm mask `0x1e..0x1c` clears only bit `0x4`), then restores the saved interrupt state (`0x8008B088`).

## Verification

`tools/verify_whole_routine_func_80080824.py` passes **298 pristine-DOL comparisons**: 42 directed combinations of disable-return values and window words (0, 4, 8, 0xC, 0xFFFFFFFF, 0xFFFFFFFB, random), plus 256 randomized cases. Each run compares the ordered OS event sequence with arguments (disable, set-handler `(0x10, 0x800806E8)`, unmask `0x8000`, restore with the disable return) and the final word at `0xCC006828`. The four OS call targets are decoded from the DOL and asserted. The `0xCC000000` page is mapped as ordinary memory; the hardware effects of the bit writes are not modeled.

Report: `build/research/whole-routine-func-80080824-verification.json`

## Build and inventory

- All 28 whole-routine verifiers were re-run against the changed candidate file and pass.
- Inventory: **1,523 / 2,385 routines verified** (was 1,522), 300,600 verified bytes (**36.31% of game code**), 507 assembly fallbacks (459,520 bytes).
- Original-source build succeeds. Kitchen render verification passes 1,536 cases. 13-input reconciliation passes at 36.31% verified.
- The first inventory run after the rebuild again printed a stale total (1,522 / 299,616). A second run gave the expected 1,523 / 300,600, and reconciliation was re-run against that final inventory. This is the same stale-first-read pattern seen at checkpoint 345; the cause is not yet identified, so the rule is to re-run the inventory until it is stable before recording numbers.
- Pristine DOL SHA-1 re-checked: unchanged.

## Limits

- The build is relocatable and **not a matching DOL**. No boot or gameplay validation was performed.
- The MMIO word at `0xCC006828` is modeled as plain memory; its hardware effect is not verified.
- The interrupt handler at `0x800806E8` is referenced by address only; it is not recovered or verified in this checkpoint.

## Next work

- `func_8008E980` (112 bytes) is the remaining item in the 112-byte group. `func_8008BC40` is in the OS range.
- Still deferred: `func_8007EDB8` (`r12` return), `func_800ABFD0` (MMIO), `func_800C9198` (`OSPanic`), `func_800B6178` (varargs), `func_8008BCB0` (MMIO), `func_800BAAA4` (stack arguments), `func_800C9F28` (MMIO), `func_800CB8E4` (DSP/AI), `func_800BF25C` (needs `func_800BF4C4`).
