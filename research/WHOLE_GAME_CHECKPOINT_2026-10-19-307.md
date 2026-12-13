# Whole-game checkpoint 307 — CCC8 player-state status flags

Date: 2026-10-19  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Recovery increment

Recovered the `func_8004AFAC` block from `0x8004CCC8` through the `0x8004CD38` join in `research/player_combat_zero_target_ccc8_status_flags.cpp`.

- Player float at `+0x87D4` must equal `100.0` (`0x800F4AF8`), and the player word at `+0x87D8` must be 0.
- `self+0x8C` must be greater than `50.0` (`0x800F4B44`); NaN does not pass.
- If `self+0x30C == 0`: `r29 |= 0x8000`.
- Else if `self+0x308 == 0`: `r28 |= 0x40`.
- Otherwise no change.

No calls are made on this path.

## Verification

`tools/verify_player_combat_zero_target_ccc8_status_flags.py` passes **5,323 pristine-DOL comparisons**, comparing the full 0x400-byte instance and returned `r28`/`r29`. The grid covers each equality and ordering boundary (100.0 vs 99.9/100.1, count 0 vs nonzero, 50.0 vs its neighbors, NaN, infinities) and the three `0x30C`/`0x308` combinations, plus randomized memory.

Report: `build/research/player-combat-zero-target-ccc8-status-flags-verification.json`

## Build and inventory

- `tools/build_original.py` and `tools/build_full_game_inventory.py` include the CCC8 candidate.
- Original-source build succeeds.
- Kitchen render verification passes 1,536 cases.
- Inventory: 1,487 / 2,385 routines verified; 297,216 verified code bytes including SDK/runtime; 276,800 / 771,668 game-specific bytes (35.8703%); 543 assembly fallbacks (462,904 bytes); 355 SDK/runtime routines (172,972 bytes).
- 13-input reconciliation passes.

Path-level only: `func_8004AFAC` remains an assembly fallback; no routine or byte credit is added.

## Evidence hashes

- `research/player_combat_zero_target_ccc8_status_flags.cpp`: `EADBEF61149ECDF1BF8BF43AF99BAD092223D7841DFA62F04AC58D2ED7ED3E66`
- `research/player_combat_zero_target_ccc8_status_flags.ld`: `D560BB356420A0B63A0AACBED56E64753C58B873AEE6A9F56A7A8A8F8FC0022D`
- `tools/verify_player_combat_zero_target_ccc8_status_flags.py`: `50632F7990AF03488D2BBCCB78EE87359D6945833BBA9BEAAABD732973C2F495`
- `build/research/player-combat-zero-target-ccc8-status-flags-verification.json`: `4555D676775861C37A0611D0BD8FB5C36C0D58714A39F77AF02BFC0BF3E36256`
- `tools/build_original.py`: `C72C64AB01004A5507E20881E008A29F798EDBF48ECE482287425C4084358DC8`
- `tools/build_full_game_inventory.py`: `AA5A34A0F339B8C69113E2CD2D3EF579115DC9E571F843C0B6BBB21347B2D7C5`
- `build/research/kitchen-render-verification.json`: `44E568DC209D71420853D2E758B42AFB5F58B740FCF84DF86DC603B39A71A61D`
- `build/original-build/original_recovered_all.o`: `B5E1F669597500E5E943FDF055F7DD534C464D0958CEDCAAAF32980037232A7B`
- `build/original-build/original_build_manifest.json`: `0120CF5C225102A34FD1A977628E2909ADFDD56FB727CF721B9DD07DACB133D7`
- `research/FULL_GAME_PROGRESS.json`: `A9BDE06B773A9B5706C320D321D0E677E4611230827D9609C7859763BC6953CD`
- `research/FULL_GAME_PROGRESS.md`: `885C9E07E82BE28B7E2F6238B1DF3A3E02C8F4FC086EC6544E7B9C26D537DC20`
- `research/MERGED_DECOMP_PROGRESS.json`: `ACE57BD0426E8316CB7F6188C443EF8B185EF656285A18030E78AE7B63DA41AB`
- `research/MERGED_DECOMP_PROGRESS.md`: `6676B3B53D93F075A8F25A49FF1D99ACF8E3AF5087305B54FFD3474632B588AB`
- `BASELINE_MANIFEST.json` unchanged: `5764FB0D3B8000CF5251544E54F5D04BAF8DFD6786E89711D2A58DBF2E9ED154`

## Limits

- The original-source build is relocatable and **not a matching DOL**. No boot or gameplay validation was performed.
- The whole-game assignment **remains in progress**.

## Next work

- `0x8004CD38`–`0x8004CDE8`: the `0xB36C` (`player+0xB36C`, compared against `0x800F4B50`) and `0x87AD` player gates and their flag stores.
- Then the remainder of `func_8004AFAC` from `0x8004CDE8` onward.
