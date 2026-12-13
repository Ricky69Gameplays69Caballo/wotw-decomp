# Whole-game checkpoint 300 — C75C random object-state selection

Date: 2026-10-19  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Recovery increment

Recovered the `func_8004AFAC` branch from `0x8004C75C` through the join at `0x8004C858` as readable C in `research/player_combat_zero_target_c75c_random_state.cpp`. The branch takes two deterministic RNG values modulo 100, calls the original `IsObjectABomb` classifier for the selected environment object, and routes through signed-byte probability thresholds. Bombs select state 2; non-bombs select state 1, 2, or 3 by the threshold tests. State 1 stores the FPS value in the action timer; all outcomes store the selected state at `self+0x40`.

`tools/verify_player_combat_zero_target_c75c_random_state.py` passes **550 pristine-DOL comparisons**. It compares the complete 0x400-byte instance and stops at C858. The DOL's `rand` routine is intercepted identically at its call boundary with deterministic values; the original bomb classifier at `0x80031F18` executes directly from the DOL. Coverage includes all classifier arena/subtype hit pairs and non-hit, random roll boundaries, signed threshold limits, FPS values, and randomized fixtures.

The path is integrated into the original-source candidate build and full-game inventory as a verified path segment, without routine or byte credit. The original-source relocatable build succeeds with **249 source modules**. Kitchen render verification passes **1,536 cases**. Inventory refresh and **13-input reconciliation** pass. Current inventory remains **1,487/2,385 routines**, **297,216/965,056 total code bytes**, **276,800/771,668 game-specific bytes (35.8703%)**, **543 assembly fallbacks / 462,904 bytes**, and **355 SDK/runtime routines / 172,972 bytes**. `func_8004AFAC` remains an assembly fallback overall. Build remains nonmatching; no boot/gameplay validation was performed.

## Evidence and build hashes

- C75C differential report: `build/research/player-combat-zero-target-c75c-random-state-verification.json` (SHA-256 `BF3AFD2DD28E7DF36BBA8D4F740657AAA9F04CF04F9F0F51C4B237738E4B2A8E`)
- C75C candidate: `research/player_combat_zero_target_c75c_random_state.cpp` (SHA-256 `4405A5E695F366017C32CB527C2E289989CBA2F05992ED5BB7EF25EAAB9A25E1`)
- C75C linker script: `research/player_combat_zero_target_c75c_random_state.ld` (SHA-256 `D560BB356420A0B63A0AACBED56E64753C58B873AEE6A9F56A7A8A8F8FC0022D`)
- C75C verifier: `tools/verify_player_combat_zero_target_c75c_random_state.py` (SHA-256 `3C1F3014C82A8A202BAF54E2F4E009A195AF59E8BA769DF26796E7C034CEB6C8`)
- Original build integration: `tools/build_original.py` (SHA-256 `2BD6090763333E176D844C63A7BBBE63D79DC62021D75E2BCA468EA30BA52585`)
- Inventory integration: `tools/build_full_game_inventory.py` (SHA-256 `10FBC103CEC6BD11BDADC622AE987EFD73FBF020CED704FF23ABECE716923A2A`)
- Original-source bundle: `build/original-build/original_recovered_all.o` (SHA-256 `59F7679901C6C5906C83E7F01F876D0096F8321B0B78CC42F53D89D2BC852C37`)
- Original-source build manifest: `build/original-build/original_build_manifest.json` (SHA-256 `F79284FEC3C3181A7EFE2B3544D8E76CFE1A5F5E7EB162267FD746C2D6563DED`)
- Kitchen render report: `build/research/kitchen-render-verification.json` (SHA-256 `89A91118C1ED84D5FC0848F6990722619ABF3319B2221F74E56D7617FE449A33`)
- Full-game inventory JSON: `research/FULL_GAME_PROGRESS.json` (SHA-256 `FC4C02177C103D8D8AFDB0064B120D62789BEFE9944F2D9ACB1FE7478FFAFA65`)
- Full-game inventory Markdown: `research/FULL_GAME_PROGRESS.md` (SHA-256 `AB110E942318A021E84E334A67297160131703DB69AD7E5720DEF03DA07F59AA`)
- Merged progress JSON: `research/MERGED_DECOMP_PROGRESS.json` (SHA-256 `D25D477C5EBE7DAF577A118738202AAA9BADF72C96AE13345D629B46C3AA17F5`)
- Merged progress Markdown: `research/MERGED_DECOMP_PROGRESS.md` (SHA-256 `CE0A74BC83705005C909790293AF8269D2F65B91056C6C5807B2C65F06EBC374`)
- `BASELINE_MANIFEST.json` unchanged (SHA-256 `5764FB0D3B8000CF5251544E54F5D04BAF8DFD6786E89711D2A58DBF2E9ED154`)

## Changed paths

- `research/player_combat_zero_target_c75c_random_state.cpp` and `.ld`
- `tools/verify_player_combat_zero_target_c75c_random_state.py`
- `tools/build_original.py` and `tools/build_full_game_inventory.py`
- `build/research/` C75C report, object and ELF; refreshed Kitchen render report
- `build/original-build/` refreshed original-source bundle and manifest
- `research/FULL_GAME_PROGRESS.json` and `.md`; `research/MERGED_DECOMP_PROGRESS.json` and `.md`
- `NEXT_STEPS.txt`, `WORKSPACE_STATUS.txt`, and this checkpoint

## Next work

Continue at `0x8004C858` through the state-2 follow-up, route-bit gates, and subsequent combat/action-timer branches of `func_8004AFAC`. Then continue across the whole-game backlog: battle lifecycle, arena event logic, engine/bootstrap, frontend/audio, SDK/runtime, and DOL/data-layout recovery. Do not count these path segments toward routine or byte completion.
