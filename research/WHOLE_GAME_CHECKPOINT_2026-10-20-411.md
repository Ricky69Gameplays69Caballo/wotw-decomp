# Whole-game checkpoint 411 — func_800C53BC table entry gate; func_800BBF20 deferred

Date: 2026-10-20  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Deferred

`func_800BBF20` (192 bytes) computes per-element values with `fmadds` (fused multiply-add) chains and stores a `0x7FC00000` NaN. Matching fused single-precision results exactly needs the same verified fused model that `func_800816B4` needs, so it is recorded in `research/HARD_ROUTINES_LIST.md`.

## Change

Added the complete 196-byte routine `func_800C53BC(argument1)` to `research/whole_routine_candidates.cpp`. For the 0x64-byte table entry at `0x8020741C + argument1 * 0x64`, it does nothing when the word at `+0x5C` is zero. Otherwise it scans the first 0xF0-byte record at `0x8020921C` only: the scan counter exits after one step, so this is the only record examined. When that record's word at `+4` is nonzero and its word at `+0` equals the entry address, it clears the record's words at `+4`, `+0x80`, `+0x84` and `+0xE4`, and remembers slot 0. It then calls `func_800C4E58(argument1)` and `func_800C4CF0(argument1)`, and when slot 0 was found, `func_800C6C00(record)`.

## Verification

`tools/verify_whole_routine_func_800c53bc.py` passes **96 pristine-DOL comparisons**: 36 with the flag zero, 16 with a matching active record, and 44 with a missed record. Table indices 0 to 5 are used. The three bl sites are decoded from the DOL and asserted (0x800C5444, 0x800C544C and 0x800C5468). Each callee is intercepted with its argument recorded in order. The table, the record array and the recorded calls are compared in full.

Report: `build/research/whole-routine-func-800c53bc-verification.json`

## Build and inventory

- All 87 whole-routine verifiers pass against the changed candidate file.
- Run order: build, Kitchen render, inventory, reconciliation. Inventory: **1,583 / 2,385 routines verified**, 308,736 verified bytes (**37.36% of game code**), 447 assembly fallbacks (451,384 bytes).
- Kitchen render verification passes 1,536 cases; 13-input reconciliation passes at 37.36%.

## Limits

- The build is relocatable and **not a matching DOL**. No boot or gameplay validation was performed.
- The three callees are intercepted, not re-executed.
- The one-record scan reflects the original's counter behaviour (`addic.` exits after one step); this was read from the assembly and checked by the verifier, not from game behaviour.
