# Whole-game checkpoint 425 — func_800C2CD4 table compaction

Date: 2026-10-22  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Change

Added `func_800C2CD4()` (276 bytes) to `research/whole_routine_candidates.cpp`: compacts the 12-byte table at `0x80204C9C` whose count is at `0x80259788`. Phase 1 merges adjacent active entries walking down from the last entry. Phase 2 moves active entries into empty slots. The count is reduced by the number of empty entries when that is smaller. It returns the original count.

## Verification

`tools/verify_whole_routine_func_800c2cd4.py` passes **96 pristine-DOL comparisons** with counts 1 to 4. Count 0 is excluded: the original's merge loop does not terminate for it. The fixture chains adjacent entries in about half the cases so the merge pass fires, and zeroes about a third of the active flags so the compaction pass moves entries. The return value, the count word and the table are compared in full. The routine makes no calls.

## Build and inventory

- All 119 whole-routine verifiers pass against the current candidate file.
- Run order: sweep, build, Kitchen render, inventory, reconciliation.
- Inventory: **1,618 / 2,387 functions verified**, 315,620 verified bytes (**38.26% of game code**), 414 assembly fallbacks (444,500 bytes).
- Kitchen render verification passes 1,536 cases; 13-input reconciliation passes at 38.26%.

## Next

- `func_800CD878` (292 bytes): a cleanup loop over three table ranges that calls through the global function pointer at `0x8025989C` (blrl). It needs the rest of the routine read (past `0x800CD94C`), and the verifier must give the indirect call a fixture target. Not started.
- Hard, skipped under the goal: `PSMTXInverse`, `func_800AE6F4`, `func_800815C8`, and the list in `research/HARD_ROUTINES_LIST.md`.

## Limits

- The build is relocatable and **not a matching DOL**. No boot or gameplay validation was performed.
- Intercepted callees are not re-executed.
