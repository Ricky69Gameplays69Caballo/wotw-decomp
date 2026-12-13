# Whole-game checkpoint 298 — C5E0 waypoint scans

Date: 2026-10-19  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Recovery increment

Recovered the `func_8004AFAC` spatial scan from `0x8004C5E0` through the C720 continuation. First, when both `self+0x300` and `player+0x87D8` are nonzero, it compares the player's X/Z coordinates with the indexed entry in waypoint table `0x801825BC`; if vector magnitude is below `0x800F4B3C`, it increments `self+0x130` and wraps the byte to zero at index 8. Separately, when arena id is 6 and player state is 56 or 57, it performs the same scan against table `0x8018261C`, using `self+0x131`.

`tools/verify_player_combat_zero_target_c5e0_waypoint_scans.py` passes **5,696 pristine-DOL comparisons**. Coverage includes active-player gates, both tables, indices 0, 1, 6, 7, 8 and 255, near and far points, arena/player-state combinations, and randomized inputs. The independently verified `MATHS_VectorMagnitude__FP5Vec3F` runs from the DOL; the complete AI instance and preserved `r28`/`r29` are compared.

The path is integrated into the original-source build and full-game inventory. Original-source relocatable build succeeds with **247 modules**. Kitchen render verification passes **1,536 cases**. Inventory refresh and **13-input reconciliation** pass. This path adds no routine or byte credit. Inventory remains **1,487/2,385 routines**, **297,216/965,056 total code bytes**, **276,800/771,668 game-specific bytes (35.8703%)**, **543 assembly fallbacks / 462,904 bytes**, and **355 SDK/runtime routines / 172,972 bytes**. `func_8004AFAC` remains an assembly fallback overall. The build is nonmatching; no boot/gameplay validation was performed.

## Evidence and build hashes

- C5E0 waypoint-scan report: `build/research/player-combat-zero-target-c5e0-waypoint-scans-verification.json` (SHA-256 `26C6F1FF2A68F90DACBAD0614B1E2937467DA706D3FBE86E14D2606F1947AE1F`)
- C5E0 candidate: `research/player_combat_zero_target_c5e0_waypoint_scans.cpp` (SHA-256 `201540B1122A8F5CC237811950C9BDA9C8669E20C6A131469CD8AF4E31FDC22E`)
- C5E0 linker script: `research/player_combat_zero_target_c5e0_waypoint_scans.ld` (SHA-256 `D560BB356420A0B63A0AACBED56E64753C58B873AEE6A9F56A7A8A8F8FC0022D`)
- C5E0 verifier: `tools/verify_player_combat_zero_target_c5e0_waypoint_scans.py` (SHA-256 `EC284AE6B2FBB2034AD061DFFB8E3DA323777578C535BAF8730FF10CB2D0ACB8`)
- Original build integration: `tools/build_original.py` (SHA-256 `01EFF7021374680D408634A74132C2014A6B74729A03BB3AEEA671AE847A71FA`)
- Inventory integration: `tools/build_full_game_inventory.py` (SHA-256 `2AA47AF8D0801127D57A8816BF547BB4F41F66C63153CDB386183C1BE000CC1D`)
- Original-source bundle: `build/original-build/original_recovered_all.o` (SHA-256 `BC54C637932C0336C0EF49519434E9B3D83D2F0D8C9FBCD7E2917F81A2869D49`)
- Original-source manifest: `build/original-build/original_build_manifest.json` (SHA-256 `5A034FE91E2F46745D2AFF6CA5382892640052CF5C9DF5CF31F8C4BD0366CBC4`)
- Kitchen render report: `build/research/kitchen-render-verification.json` (SHA-256 `CC96AC4A71BE54D1ABA486BFD780EDDA8704F3582D4ED5DAC95D70C354FA8518`)
- Full-game inventory JSON: `research/FULL_GAME_PROGRESS.json` (SHA-256 `0748E7CF99B3C63E7BC73C02C9AC278439D95632A8509004624A47B9EE17ED30`)
- Full-game inventory Markdown: `research/FULL_GAME_PROGRESS.md` (SHA-256 `94D34758E43C00ABC5E390F0EE8EAFE651AAB30C1F08773CF4ECFF20DCE751F5`)
- Merged progress JSON: `research/MERGED_DECOMP_PROGRESS.json` (SHA-256 `C00D432E3721E61EE7B7BC999C4C1FAA5525A81F87AF0680E01C1A3EC078DEE5`)
- Merged progress Markdown: `research/MERGED_DECOMP_PROGRESS.md` (SHA-256 `483704B01D00D1B5CDD4CE60605AD3BF933DF79AACBF8D76F4137BB1350EFA4D`)
- Baseline manifest remains at previously recorded SHA-256 `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154`.

## Changed paths

- `research/player_combat_zero_target_c5e0_waypoint_scans.cpp` and `.ld`
- `tools/verify_player_combat_zero_target_c5e0_waypoint_scans.py`
- `tools/build_original.py`
- `tools/build_full_game_inventory.py`
- `build/research/` C5E0 report, ELF, and object; refreshed Kitchen render artifacts
- `build/original-build/` refreshed original-source bundle and manifest
- `research/FULL_GAME_PROGRESS.json` and `.md`
- `research/MERGED_DECOMP_PROGRESS.json` and `.md`
- `NEXT_STEPS.txt`
- `WORKSPACE_STATUS.txt`
- `research/WHOLE_GAME_CHECKPOINT_2026-10-19-298.md`

## Next work

Continue at `0x8004C720`, where `func_8004AFAC` calls the already verified `func_8004A7C0` and then branches into combat-state, random-selection, and action-timer handling. Recover these caller paths, then broaden into the remaining original-game subsystems.
