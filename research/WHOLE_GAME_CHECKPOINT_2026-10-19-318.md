# Whole-game checkpoint 318 — first whole-routine credit since checkpoint 302

Date: 2026-10-19  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Change

Recovered the complete 64-byte routine `func_800BFACC` (0x800BFACC) in `research/whole_routine_candidates.cpp`. It calls `func_800C124C` (called through its absolute address) and then clears five 32-bit words in the block at 0x802583F8. It returns to LR with no return value and an unchanged stack.

This is a whole-routine credit, unlike the path segments of checkpoints 303–317, which added none. It is the first such credit since checkpoint 302, and it follows the user's direction to continue with easier, self-contained parts.

## Verification

`tools/verify_whole_routine_func_800bfacc.py` passes **256 pristine-DOL comparisons**. For each case it compares the five target words, five guard words around the block, the stack pointer, and the return through LR. The call to `func_800C124C` is intercepted at its call boundary, once per case, with the call-site target decoded from the DOL `bl` at `0x800BFAD8`.

Report: `build/research/whole-routine-func-800bfacc-verification.json`

## Build and inventory

- `tools/build_original.py` compiles `research/whole_routine_candidates.cpp` into the relocatable bundle.
- `tools/build_full_game_inventory.py` ingests the report under suite `whole_routine`.
- Original-source build succeeds. Kitchen render verification passes 1,536 cases. 13-input reconciliation passes.
- Inventory: **1,488 / 2,385 routines verified** (was 1,487); 297,280 verified code bytes including SDK/runtime (was 297,216); 542 assembly fallbacks (462,840 bytes, was 543 / 462,904); game-specific verified share is now about 35.88% of game code.

## Limits

- The original-source build is relocatable and **not a matching DOL**. No boot or gameplay validation was performed.
- The routine's `func_800C124C` callee is intercepted, not recovered, so this credit covers `func_800BFACC`'s own behavior only.
- The whole game remains unfinished. The assignment is still in progress.

## Evidence hashes

- `research/whole_routine_candidates.cpp`: `DB26928D530FB1829604831B9CA0E0EA01ED901367A9B3722B8113AF0DCAA64A`
- `research/whole_routine_candidates.ld`: `D560BB356420A0B63A0AACBED56E64753C58B873AEE6A9F56A7A8A8F8FC0022D`
- `tools/verify_whole_routine_func_800bfacc.py`: `B224E4A59E605410B7330DABFE4BE89C904B09F1C2D9B03B1D51DB362C083298`
- `build/research/whole-routine-func-800bfacc-verification.json`: `19180E341514F3782FF60C9DE4D4ACC757671DF8802F51BE419151F5188B631C`
- `tools/build_original.py`: `E50BB2456EF898ED4FA4FD2EB090E806E259656A92E0D3C917D7487DEEC0C7F9`
- `tools/build_full_game_inventory.py`: `1492C161B2576B476A746E46C7CEEA0711D8648EF450A5EFD20A0C6CB70F0927`
- `build/research/kitchen-render-verification.json`: `A386DA7FC7E450A1BFAF331031A97227D518D86D388E26E6E74E4229DF776F55`
- `build/original-build/original_recovered_all.o`: `798290CC1C6A2F4ED4F00C8BFA671F8E6AA6DA8C6347F336265FF8CFA6434D80`
- `build/original-build/original_build_manifest.json`: `182F116BF13E05987C63091B3B725CBCC16289479031D10903360C88556804B4`
- `research/FULL_GAME_PROGRESS.json`: `151373079029860795733B40D924EE33830763D5FED48E4B8B12625BF304BECC`
- `research/FULL_GAME_PROGRESS.md`: `E78A922A98BCD59DF4FC230AB48A0243215BF8B97AA532A5776F2E1EB1EE33C5`
- `research/MERGED_DECOMP_PROGRESS.json`: `5EA80F0C9C122D3482A9E534001C76275545C5F748959724EC6E2F7C677F8923`
- `research/MERGED_DECOMP_PROGRESS.md`: `FF4103E8DE38B41A12552DC45E84BC27A0C750F0A56FF0567A3FFDA019811D88`
- `BASELINE_MANIFEST.json` unchanged: `5764FB0D3B8000CF5251544E54F5D04BAF8DFD6786E89711D2A58DBF2E9ED154`

## Next work

- Pick the next small, self-contained game routine (non-SDK, no return-register ABI adapter needed) and repeat: asm read, candidate, differential verifier with call-boundary interception, one `ingest` line, build, inventory.
- Candidates considered and deferred: `func_8007EDB8` (returns in `r12`, needs an ABI adapter) and `func_800ABFD0` (writes hardware MMIO at `0xCC006828`/`0xCC00643C`, which the harness does not map).
