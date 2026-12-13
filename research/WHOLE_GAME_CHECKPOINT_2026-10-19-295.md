# Whole-game checkpoint 295 — D7F4 caller return

Date: 2026-10-19  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Recovery increment

Recovered `func_8004AFAC` from `0x8004C3E0` through the shared `0x8004C418` join. The C3E0 block calls the already reconstructed and verified `func_8004D7F4`, preserves the `r28` state, and accumulates bits `0x20`, `0x40`, and `0x80` into `r29`. The new candidate composes the actual DOL D7F4 routine as a dependency.

`tools/verify_player_combat_zero_target_d7f4_return.py` passes **3,584 pristine-DOL comparisons** across FPS values, signed input-byte boundaries, randomized flags, and register patterns. It compares route, `r28`, `r29`, the full AI instance, and full DOL RNG index/table state. The preceding C378 property-roll segment still passes **2,720 cases**.

The new segment is integrated into the original-source bundle and full-game path inventory. Original-source relocatable build succeeds with **242 modules**. Kitchen render verification passes **1,536 cases**. Inventory refresh and **13-input reconciliation** pass. These path-level results add no routine or byte credit. Inventory remains **1,487/2,385 routines**, **297,216/965,056 total code bytes**, **276,800/771,668 game-specific bytes (35.8703%)**, **543 assembly fallbacks / 462,904 bytes**, and **355 SDK/runtime routines / 172,972 bytes**. `func_8004AFAC` remains an assembly fallback overall. The build is nonmatching; no boot/gameplay validation was performed.

## Evidence and build hashes

- D7F4 return report: `build/research/player-combat-zero-target-d7f4-return-verification.json` (SHA-256 `EC2860322B797B903DDC0967B2CF99997E7E364DD23DCA383598DB270D7C5326`)
- D7F4 return candidate: `research/player_combat_zero_target_d7f4_return_path.cpp` (SHA-256 `5D7FBEA99711D4C9A26CB33389F0AB20BA482A99357C77B036590148DDB4CE5D`)
- D7F4 return linker script: `research/player_combat_zero_target_d7f4_return_path.ld` (SHA-256 `D560BB356420A0B63A0AACBED56E64753C58B873AEE6A9F56A7A8A8F8FC0022D`)
- D7F4 return verifier: `tools/verify_player_combat_zero_target_d7f4_return.py` (SHA-256 `129CF663465BE03A9E8D2636E0624321B48F11808556B07F276E8367C0EB98E6`)
- Original build integration: `tools/build_original.py` (SHA-256 `D8CD6431847087257D3EF990EF86C2DE3473396EA0E016559FD06A432D543450`)
- Inventory integration: `tools/build_full_game_inventory.py` (SHA-256 `CB3803B4414EDFABA4BA48313252751005DBD406D3245E7B65543203815FB687`)
- Original-source bundle: `build/original-build/original_recovered_all.o` (SHA-256 `6BC217FFA00FA43D1AD011E084E728D74BE561A95230234676C857D078983A00`)
- Original-source manifest: `build/original-build/original_build_manifest.json` (SHA-256 `FCD8CB7F7ED2D519EBF0F0079627F2997C15E6237A3C6BC3E94A0701F027F19D`)
- Kitchen render report: `build/research/kitchen-render-verification.json` (SHA-256 `ADA13EBB8625A3B97086A104E658B51DCA812B5EC356102B35F3F0873EE030B6`)
- Full-game inventory JSON: `research/FULL_GAME_PROGRESS.json` (SHA-256 `11927D91A45868331E411F1753B806FF0D2C39CB4A82D979A54FD4EFB2EB2C42`)
- Full-game inventory Markdown: `research/FULL_GAME_PROGRESS.md` (SHA-256 `7F1F67C670441395896440CDCA226C89DCE95E2E60A65A313266C5FDE3DA3E8B`)
- Merged progress JSON: `research/MERGED_DECOMP_PROGRESS.json` (SHA-256 `303B8535EFD65FA021CEEFD5456ADC84268C25DE4E9ED6420B071B3E668BD771`)
- Merged progress Markdown: `research/MERGED_DECOMP_PROGRESS.md` (SHA-256 `096E5931AFB6BEDF7CB2BCDC4C00AA2EA2E7BC1F09A28EA8D80AA3E78311B23C`)
- Baseline manifest remains at the previously recorded SHA-256 `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154`.

## Changed paths

- `research/player_combat_zero_target_d7f4_return_path.cpp` and `.ld`
- `tools/verify_player_combat_zero_target_d7f4_return.py`
- `tools/build_original.py`
- `tools/build_full_game_inventory.py`
- `build/research/` D7F4 return report, ELF, and object; refreshed Kitchen render artifacts
- `build/original-build/` refreshed original-source bundle and manifest
- `research/FULL_GAME_PROGRESS.json` and `.md`
- `research/MERGED_DECOMP_PROGRESS.json` and `.md`
- `NEXT_STEPS.txt`
- `WORKSPACE_STATUS.txt`
- `research/WHOLE_GAME_CHECKPOINT_2026-10-19-295.md`

## Next work

Continue at `0x8004C418` to recover the remainder of the `func_8004AFAC` tail and its downstream branches. Then continue through still-uncovered arena, battle lifecycle, engine/bootstrap, frontend/audio, SDK/runtime, data-layout, and linker paths while keeping routine and byte credit tied to complete verified routines.
