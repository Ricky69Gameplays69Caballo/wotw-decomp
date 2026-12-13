# Whole-game decompilation checkpoint 178 - 2026-10-19

## Recovery increment

Continued the state-6 subtype-2 branch after collision helper 0x8002C414, for the helper-return-zero path when the secondary timer flag remains clear and subobject state is not 8. The candidate updates the byte counter based on the absolute vertical-speed threshold, integrates world position from velocity, dispatches state 12 when the resulting world Y is below -100, and advances internal component +0x1B7C by 6.0. The pristine-DOL differential passes 1,253 cases covering speed threshold neighbors/signs, counter and interval boundaries, subobject values including 9, floor neighbors, and randomized cases. It compares full object memory and exact state-change call order/arguments. Collision return is forced zero; secondary-transition and substate-8 branches are excluded.

Integrated in the original-source relocatable build and inventory. Build succeeds; inventory and reconciliation across 13 inputs pass. This is partial path coverage; complete-function totals remain 1,396/2,381 and game-specific code coverage 275,080/771,668 bytes (33.0018%). Assembly fallbacks remain 630/485,040 bytes; SDK/runtime 355/172,972 bytes. No boot/play validation was run and the source output is not a matching DOL. Overall whole-game recovery remains active.

DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`. Baseline manifest SHA-256: `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154`.

## Evidence hashes (SHA-256)

- `research/environment_state6_no_collision_settle.cpp` - `c565fa04d5b463aa068b418cf7b13421ab291da3b806004cde21fd5d89ff9053`
- `research/environment_state6_no_collision_settle.ld` - `f6c62b2b789af7c5f11baf12da0effd3d85686f58155f4455e8c8a2275e49a6e`
- `tools/verify_environment_state6_no_collision_settle.py` - `8a9ebfa78a17f183f49e1c44bcdbfe543fff4f3002ae9f52c46a2977974d7cf3`
- `tools/build_original.py` - `8c3f7c03f924cfedd3b7f2179c020b95b8a4e329883deda188be83c4482e29e6`
- `tools/build_full_game_inventory.py` - `59b5ffdefad033f9997f9ab084f6ebefc8476e105c04dac0448c808f943cda13`
- `build/research/environment-state6-no-collision-settle-verification.json` - `cce6378a5070bcc70016050d33b413b328ae38173099f407cfa24d3b776cac71`
- `build/original-build/original_recovered_all.o` - `20044872753fc6811dc26ce866a2e66dc5190f8744c478d0d14cd3ab3df75a4c`
- `build/original-build/original_build_manifest.json` - `76864b34a6ac56bde95875e51e10828f5c2e50835b5b299f365eaaef3d768676`
- `research/FULL_GAME_PROGRESS.json` - `2911415cd60eaf3ab508519c20e142271060abded4252273edc60ee2bdf25642`
- `research/MERGED_DECOMP_PROGRESS.md` - `b0379d0a172f88f49cd5c4314275b822086d29dce46b7c69296cc1915322cb5a`
- `baserom.dol` - `93067230ad68901dd41f56752dc431d6c6904f75cd85d754eeea619f982adc14`
- `BASELINE_MANIFEST.json` - `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154`

## Changed paths relative to preserved baseline

- `research/environment_state6_no_collision_settle.cpp`, `.ld`
- `tools/verify_environment_state6_no_collision_settle.py`
- `tools/build_original.py`, `tools/build_full_game_inventory.py`
- `build/research/environment-state6-no-collision-settle-verification.json`
- `research/FULL_GAME_PROGRESS.json`, `research/FULL_GAME_PROGRESS.md`, `research/MERGED_DECOMP_PROGRESS.md`
- `build/original-build/original_recovered_all.o`, `build/original-build/original_build_manifest.json`
- `WORKSPACE_STATUS.txt`, `NEXT_STEPS.txt`, this checkpoint

## Next work

Continue state-6 subtype-2 when the secondary timer flag is raised, including collision response and substate-8 handling. Then continue subtype 3 and the main state-6 branch with full environment/collision fixtures. Keep expanding other game-wide systems and matching-build coverage; these state-6 path fragments do not establish full-function or full-game recovery.

Whole-game decompilation remains active and incomplete.
