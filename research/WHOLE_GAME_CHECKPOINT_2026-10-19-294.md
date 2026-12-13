# Whole-game checkpoint 294 — Zero-target property roll

Date: 2026-10-19  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Recovery increment

Recovered the `func_8004AFAC` segment beginning at `0x8004C378`. If the property object at `object+0x873C` has flag `0x400`, the code calls `DUN_RandomNumber__Fii(0, 100)` and compares its result with the signed byte at `self+0x2F2`. It stores global halfword `0x800FC962` at `self+0x5C` on success, otherwise clears the field. A positive signed delay is decremented and routes to `0x8004C418`; a nonpositive delay routes to `0x8004C3E0`.

`tools/verify_player_combat_zero_target_property_roll.py` passes **2,720 pristine-DOL differential cases**, comparing route, full player instance, stack marker, RNG table at `0x80182480`, and RNG index at `0x800FB5C0`. The verifier covers property flag on/off, signed threshold boundaries, counter edges, delays including 65535, and random fixtures.

The segment is integrated into the original-source build and full-game path inventory. Original-source relocatable build succeeds with **241 modules**. Kitchen render verification passes **1,536 cases**. Inventory refresh and **13-input reconciliation** pass. These path-level results add no routine or byte credit. Inventory remains **1,487/2,385 routines**, **297,216/965,056 total code bytes**, **276,800/771,668 game-specific bytes (35.8703%)**, **543 assembly fallbacks / 462,904 bytes**, and **355 SDK/runtime routines / 172,972 bytes**. `func_8004AFAC` remains an assembly fallback overall. The build is nonmatching; no boot/gameplay validation was performed.

## Evidence and build hashes

- Property-roll report: `build/research/player-combat-zero-target-property-roll-verification.json` (SHA-256 `DEC8EA9B494EE1438CE0FDDEC7DB9703CA944B8A4D3E32AD0247279630007AC1`)
- Property-roll candidate: `research/player_combat_zero_target_property_roll_path.cpp` (SHA-256 `1EB9D8E19B5D4A9A511AFC13DDEEAF9DACDDD8BC1254545BD8E749E8CDF4C69B`)
- Property-roll linker script: `research/player_combat_zero_target_property_roll_path.ld` (SHA-256 `D560BB356420A0B63A0AACBED56E64753C58B873AEE6A9F56A7A8A8F8FC0022D`)
- Property-roll verifier: `tools/verify_player_combat_zero_target_property_roll.py` (SHA-256 `8F6BFDFD259948F1FE85BCFB3D4C653CB5F2C1E5D1F656AFCB73AA1784686C3E`)
- Kitchen render report: `build/research/kitchen-render-verification.json` (SHA-256 `EC44C59D1B776A779051689EA84F14E3B2E9EF25914CD70234A9F09A07312FCB`)
- Original build integration: `tools/build_original.py` (SHA-256 `BC15133321B04C6ECFBB6F7547CB7A79DBA139044C6A7AD1BF275205952A75E5`)
- Inventory integration: `tools/build_full_game_inventory.py` (SHA-256 `9F8AB20BC4F38965DB11406A2C59CAD5EE1493A72709061EBE7216F54802BA06`)
- Original-source bundle: `build/original-build/original_recovered_all.o` (SHA-256 `D95FADBD3B162FD6EDC276EE6C4098D7254982CDDFE01825FBEF940BDF27EE02`)
- Original-source manifest: `build/original-build/original_build_manifest.json` (SHA-256 `9564C0CD5A91B5EB46C492081F76473794F897E8D69AE5BF7D362455F1BA1A0F`)
- Full-game inventory JSON: `research/FULL_GAME_PROGRESS.json` (SHA-256 `0699FBDDC60C103B1D16497A42F00A2F6E3B09BA21AB259F529BE109CEC2A621`)
- Full-game inventory Markdown: `research/FULL_GAME_PROGRESS.md` (SHA-256 `D9D2157B5ABF9E1DCEB2FBB8C453D5F7D67A11C5F247A108F7929D5F7B96DD34`)
- Merged progress JSON: `research/MERGED_DECOMP_PROGRESS.json` (SHA-256 `7147F502E8B5302D6569151352DCAD8D9849AF5329A0EEF298935ECBAB5354D2`)
- Merged progress Markdown: `research/MERGED_DECOMP_PROGRESS.md` (SHA-256 `94A17B5AA6EDE4B140A1C7153DB8C3D84A0017D32FC9C40B8CFF3037DEC5B6AE`)
- Baseline manifest unchanged (SHA-256 `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154`).

## Changed paths

- `research/player_combat_zero_target_property_roll_path.cpp` and `.ld`
- `tools/verify_player_combat_zero_target_property_roll.py`
- `tools/build_original.py`
- `tools/build_full_game_inventory.py`
- `build/research/` property-roll report, ELF, and object; refreshed Kitchen render report and artifacts
- `build/original-build/` refreshed original-source bundle and manifest
- `research/FULL_GAME_PROGRESS.json` and `.md`
- `research/MERGED_DECOMP_PROGRESS.json` and `.md`
- `NEXT_STEPS.txt`
- `WORKSPACE_STATUS.txt`
- `research/WHOLE_GAME_CHECKPOINT_2026-10-19-294.md`

## Next work

Continue from `0x8004C3E0` through `0x8004C418`, recovering the caller's `r29` flag updates around the already verified `func_8004D7F4` call. Then continue the rest of `func_8004AFAC` and broaden into battle lifecycle and arena special-event flows while retaining the original-game scope.
