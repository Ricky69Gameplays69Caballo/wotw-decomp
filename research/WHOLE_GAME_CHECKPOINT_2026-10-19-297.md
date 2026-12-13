# Whole-game checkpoint 297 — C418 through C5E0 tail paths

Date: 2026-10-19  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Recovery increments

Recovered the `func_8004AFAC` caller tail across three verified spans:

- `0x8004C454` through C4E0: CR3 reset, `r22` bit-4 bypass, countdown threshold, FPS-scaled decrement, and `r29` flag. **2,158** DOL comparisons pass across FPS boundaries, signed/exceptional floats, and both CR3 routes.
- `0x8004C4E0` through C558: invokes verified `func_8004A524`, updates the cached navigation result and latch, and applies stack-dependent state/`r29` flags. **912** comparisons pass; the DOL helper runs directly and navigation records plus the complete instance are compared.
- `0x8004C558` through C5E0: checks `r22` bits, stack words, player type `0x63`, and accumulates the corresponding `r29` flags. **3,584** comparisons pass, including the actual preserved CR3 field.

The C418 gate verifier was corrected during this work to encode Unicorn's CR3 field in bits 16–19 (the prior verifier observed CR2). The corrected differential still passes **1,792** cases. Earlier C3E0 D7F4-return and C378 property-roll spans continue to have their recorded 3,584- and 2,720-case results.

All three new spans are integrated into the original-source bundle and full-game path inventory. Original-source relocatable build succeeds with **246 modules**. Kitchen render verification passes **1,536 cases**. Inventory refresh and **13-input reconciliation** pass. These path-level results add no routine or byte credit. Inventory remains **1,487/2,385 routines**, **297,216/965,056 total code bytes**, **276,800/771,668 game-specific bytes (35.8703%)**, **543 assembly fallbacks / 462,904 bytes**, and **355 SDK/runtime routines / 172,972 bytes**. `func_8004AFAC` remains an assembly fallback overall. The build is nonmatching; no boot/gameplay validation was performed.

## Evidence and build hashes

- Corrected C418 report: `build/research/player-combat-zero-target-c418-stack-gate-verification.json` (SHA-256 `C0307EA686E18DE68AE8BACDD6EFBDFB70D8010343160DF7759635F8A2A5E5C3`)
- Corrected C418 verifier: `tools/verify_player_combat_zero_target_c418_stack_gate.py` (SHA-256 `ADC714F128C12B25AA3CBDD0DB7CE18293EC710DA28712E7F51AAF247A3E65A8`)
- C454 report: `build/research/player-combat-zero-target-c454-countdown-verification.json` (SHA-256 `10F30D9420288DE4D7568A204EBC1ED8D67F3D451ED7B3B7BEBA6CCFB7EAD11B`)
- C454 candidate: `research/player_combat_zero_target_c454_countdown_path.cpp` (SHA-256 `B6B5FA3DBA4CAC896AB9302A7E7778B47F43D762F3167AFF523C222C97C955CF`)
- C454 verifier: `tools/verify_player_combat_zero_target_c454_countdown.py` (SHA-256 `9BA8C59D9EBADB29D2D1866173A690EBCC93E528A3B511FCAAAC101210FFB35E`)
- C4E0 report: `build/research/player-combat-zero-target-c4e0-nav-return-verification.json` (SHA-256 `9E23FF9C82605B728402B9292DFC9BD802307D09BE51770AD336E62F6B4D4832`)
- C4E0 candidate: `research/player_combat_zero_target_c4e0_nav_return_path.cpp` (SHA-256 `D00BE5B75BEEDC29C56F8DF7A14CD8FC95127FFCD10964D741D0702008A7E5E9`)
- C4E0 verifier: `tools/verify_player_combat_zero_target_c4e0_nav_return.py` (SHA-256 `9EB71DC0BD05140A688E97387FB1743B2AFD0DAB529A0AA3D4F4996039E99D1A`)
- C558 report: `build/research/player-combat-zero-target-c558-route-flags-verification.json` (SHA-256 `A881062E636175F2E68C0736579B7579CED2CD7EC729FA846ACFA73C8115A444`)
- C558 candidate: `research/player_combat_zero_target_c558_route_flags.cpp` (SHA-256 `74E60F1A480D8570485E3932CC46B85C88623C86901A586FBA88DF5510F2FD15`)
- C558 verifier: `tools/verify_player_combat_zero_target_c558_route_flags.py` (SHA-256 `6F1B312EA33D6BE83A31F2D1031422389B1CC9C0F8713020B5FDBDFA5A5ADEBF`)
- Original build integration: `tools/build_original.py` (SHA-256 `49968E39EB811CDDFC3D5B6EB897DF277EFE6766F7E6C3917F0ED8A452A5B857`)
- Inventory integration: `tools/build_full_game_inventory.py` (SHA-256 `9D0DD4139EF881F03C9B1839485734DE7F1362ABF002F626E2E69D1527A971CD`)
- Original-source bundle: `build/original-build/original_recovered_all.o` (SHA-256 `05A8216B62BE4210E4A2CBA1DD8824837247CF4AD408EC3CBA1895B912609E62`)
- Original-source manifest: `build/original-build/original_build_manifest.json` (SHA-256 `DA85E99C19F347A6BB199A3534A71D2D1E4712C90769B939CD96055DD5DE4B03`)
- Kitchen render report: `build/research/kitchen-render-verification.json` (SHA-256 `F65EC1F20C63AC18CF0BD6C9AAFD0B679F17E7245247A5A26BF0748F3B76B9E5`)
- Full-game inventory JSON: `research/FULL_GAME_PROGRESS.json` (SHA-256 `C25BD79340E1260496EF699537E62BAEB372DA79DB44BA3BA87A182CCA400ED2`)
- Full-game inventory Markdown: `research/FULL_GAME_PROGRESS.md` (SHA-256 `C789613B8EE2FADFB29642A564A6BBE72DF230EE0CACBE52AB422D478FCB96DB`)
- Merged progress JSON: `research/MERGED_DECOMP_PROGRESS.json` (SHA-256 `38974DC96F5F85ED5929AAC456634A966E1B9023F39C251643918122BEEFACD4`)
- Merged progress Markdown: `research/MERGED_DECOMP_PROGRESS.md` (SHA-256 `794B2FB70AD61C9A173516FE46053644E7BD169D58336A7C1C1593C61BA56BF0`)
- Baseline manifest remains at the previously recorded SHA-256 `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154`.

## Changed paths

- C454, C4E0, and C558 candidate sources and linker scripts under `research/`
- Their differential verifiers under `tools/`
- Corrected C418 verifier and regenerated report
- `tools/build_original.py` and `tools/build_full_game_inventory.py`
- `build/research/` path reports and compiled artifacts; refreshed Kitchen render artifacts
- `build/original-build/` bundle and manifest
- `research/FULL_GAME_PROGRESS.json` and `.md`
- `research/MERGED_DECOMP_PROGRESS.json` and `.md`
- `NEXT_STEPS.txt` and `WORKSPACE_STATUS.txt`
- `research/WHOLE_GAME_CHECKPOINT_2026-10-19-297.md`

## Next work

Continue from `0x8004C5E0` through the spatial scan at C5E0–C678 and arena-specific state checks after C678. Then recover the remaining `func_8004AFAC` control flow and continue across other uncovered original-game subsystems.
