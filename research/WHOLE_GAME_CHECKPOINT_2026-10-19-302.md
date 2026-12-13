# Whole-game checkpoint 302 — C898 route gate

Date: 2026-10-19  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Recovery increment

Recovered the initial branch at `0x8004C898` in readable C. `research/player_combat_zero_target_c898_route_gate.cpp` reproduces the `r22 & 0x80` gate and the player sentinel byte check at `player+0x87AE`, routing to `0x8004CA24` or `0x8004C8B4`.

`tools/verify_player_combat_zero_target_c898_route_gate.py` passes **1,600 pristine-DOL comparisons**, comparing the route, full instance, and preserved `r28`/`r29`. Cases include each relevant route-bit condition and player-state boundary plus randomized inputs.

This continues checkpoint 301's C858 state-2/D7F4 dispatch gate (1,100 cases), checkpoint 300's C75C random-state selection (550), C720 nearest-object result gate (1,472), and C5E0 waypoint scans (5,696). New path is integrated into the original-source candidate build and full-game inventory with no routine or byte credit. Relocatable build succeeds with **251 source modules**. Kitchen render verification passes **1,536 cases**; inventory refresh and **13-input reconciliation** pass. Current inventory remains **1,487/2,385 routines**, **297,216/965,056 total code bytes**, **276,800/771,668 game-specific bytes (35.8703%)**, **543 assembly fallbacks / 462,904 bytes**, and **355 SDK/runtime routines / 172,972 bytes**. `func_8004AFAC` remains an assembly fallback overall. Build is nonmatching; no boot/gameplay validation was performed.

## Evidence and build hashes

- C898 differential report: `build/research/player-combat-zero-target-c898-route-gate-verification.json` (SHA-256 `62D4A121A2EEAED5A3A34D1236C0CADC6EDC1FFE86F1F6958F12A47FDFFE62D2`)
- C898 candidate: `research/player_combat_zero_target_c898_route_gate.cpp` (SHA-256 `0E9E340F199540528EFFD5B35DD47F8D094180D0158E8026FB50C6D7623EC2CE`)
- C898 linker script: `research/player_combat_zero_target_c898_route_gate.ld` (SHA-256 `D560BB356420A0B63A0AACBED56E64753C58B873AEE6A9F56A7A8A8F8FC0022D`)
- C898 verifier: `tools/verify_player_combat_zero_target_c898_route_gate.py` (SHA-256 `7A574C77C7A1EF1C7A74235CFC15F5AA677C5FB533C1C81F0F322D39525FE0DC`)
- Original build integration: `tools/build_original.py` (SHA-256 `61E637AD1A96B9A90867B74A3B5C7667632FB4853F420EEFA525105D12ADCD0A`)
- Inventory integration: `tools/build_full_game_inventory.py` (SHA-256 `F2B592C3F2A7B6EA375B66B3CD4C7F3EEA6D9E751C1876D79624A234AF06C0E6`)
- Original-source bundle: `build/original-build/original_recovered_all.o` (SHA-256 `28D7B2D1E9A4ED14684BB4414444ABF334B59DFD1A188E11477500B3B63C0917`)
- Original-source build manifest: `build/original-build/original_build_manifest.json` (SHA-256 `6D5CC0935FB78AD502FDA06D0C2D4CD033E58BE317DEE68E6ADCA35B0C5EF44B`)
- Kitchen render report: `build/research/kitchen-render-verification.json` (SHA-256 `56390043562F298EB96934A16DAF72838860FA4E81352FDC71202FDEAFD8E033`)
- Full-game inventory JSON: `research/FULL_GAME_PROGRESS.json` (SHA-256 `E481B2AC929A45AD66FD57419AC3CB7341CF94B8C2F091814B61868722875707`)
- Full-game inventory Markdown: `research/FULL_GAME_PROGRESS.md` (SHA-256 `5D706ADD4B5FFFF826030B71BCD56615383E351D16EF95BA64C538EC860E68DB`)
- Merged progress JSON: `research/MERGED_DECOMP_PROGRESS.json` (SHA-256 `DB0A162A6BEB1863A12A02DC3C6BFE56535C94DB6AF7CDE8245C650602CF2A07`)
- Merged progress Markdown: `research/MERGED_DECOMP_PROGRESS.md` (SHA-256 `BC400AE408D52A51B04BA8029A107B3D1EC2EC68A3DF12D0C837E65222BFE128`)
- `BASELINE_MANIFEST.json` unchanged (SHA-256 `5764FB0D3B8000CF5251544E54F5D04BAF8DFD6786E89711D2A58DBF2E9ED154`)

## Changed paths

- `research/player_combat_zero_target_c898_route_gate.cpp` and `.ld`
- `tools/verify_player_combat_zero_target_c898_route_gate.py`
- `tools/build_original.py` and `tools/build_full_game_inventory.py`
- `build/research/` C898 report, object and ELF; refreshed Kitchen report
- `build/original-build/` original-source bundle and manifest
- `research/FULL_GAME_PROGRESS.json` and `.md`; `research/MERGED_DECOMP_PROGRESS.json` and `.md`
- `NEXT_STEPS.txt`, `WORKSPACE_STATUS.txt`, and this checkpoint

## Next work

Continue at `0x8004C8B4` through the sentinel action-timer and random threshold branches to the later `CA30` join, then recover subsequent `func_8004AFAC` logic. Preserve the full-game scope beyond this combat caller path.
