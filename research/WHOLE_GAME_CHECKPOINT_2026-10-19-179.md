# Whole-game decompilation checkpoint 179 - 2026-10-19

## Recovery increment

Expanded state-6 subtype-2 no-collision recovery to include the threshold-raised secondary transition, still with collision return forced to zero and subobject state not 8. When vertical speed is within the small threshold, the byte counter increments and is compared with half the global interval. On threshold, the object clears its velocity and counter, selects state 9 when the subobject tag is 9 or state 3 otherwise, then continues through position integration and floor-triggered state 12. The clear-threshold path remains covered as well. Original-DOL differential testing now passes 1,445 cases with full object memory and state-change call comparisons.

The candidate is integrated in the relocatable original-source build and inventory. Build, inventory generation and reconciliation across 13 inputs pass. Partial paths do not change full-routine coverage: 1,396/2,381 complete verified functions; 275,080/771,668 game-specific code bytes (33.0018%). There are 630 assembly fallbacks/485,040 bytes and 355 SDK/runtime routines/172,972 bytes. The collision response return is controlled in the harness; subobject-state-8 and nonzero collision-response branches remain outside this candidate. No boot/play validation was performed. Output is not a matching DOL; the whole-game task remains active.

DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`. Baseline manifest SHA-256: `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154`.

## Evidence hashes (SHA-256)

- `research/environment_state6_no_collision_settle.cpp` - `2b585746284708b9ef2545b99404ca494b1d987d5b66adc89e7fb7840784ad35`
- `research/environment_state6_no_collision_settle.ld` - `f6c62b2b789af7c5f11baf12da0effd3d85686f58155f4455e8c8a2275e49a6e`
- `tools/verify_environment_state6_no_collision_settle.py` - `a8bbad813eef5ae3e4377aa6b8a96d7378d71cfa929cf0760fc5c72e0f57fe3f`
- `tools/build_original.py` - `8c3f7c03f924cfedd3b7f2179c020b95b8a4e329883deda188be83c4482e29e6`
- `tools/build_full_game_inventory.py` - `974dc8ef0b0e25a89ec937543094bbf5f09b654a0dded5dc11ccf43335423e94`
- `build/research/environment-state6-no-collision-settle-verification.json` - `c3d5fcbea2dfc8c83d5c18fb2a23235c8f8d07c822e99ceede533c6592e79f9c`
- `build/original-build/original_recovered_all.o` - `8d04144e6c7f1bbaa479badd8d8c17f65437b7a31e91082a91e6722db56770e6`
- `build/original-build/original_build_manifest.json` - `c8b27ffbb01e206f36534b860cdc2235c42d2ffc3d48105dfb6b252545fac1c5`
- `research/FULL_GAME_PROGRESS.json` - `81b37a1cf6244d31d463f078f6cc6574fa132edd573a6f690ac5b8b35c56c774`
- `research/MERGED_DECOMP_PROGRESS.md` - `b0379d0a172f88f49cd5c4314275b822086d29dce46b7c69296cc1915322cb5a`
- `baserom.dol` - `93067230ad68901dd41f56752dc431d6c6904f75cd85d754eeea619f982adc14`
- `BASELINE_MANIFEST.json` - `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154`

## Changed paths relative to preserved baseline

- `research/environment_state6_no_collision_settle.cpp`
- `tools/verify_environment_state6_no_collision_settle.py`, `tools/build_full_game_inventory.py`
- `build/research/environment-state6-no-collision-settle-verification.json`
- `research/FULL_GAME_PROGRESS.json`, `research/FULL_GAME_PROGRESS.md`, `research/MERGED_DECOMP_PROGRESS.md`
- `build/original-build/original_recovered_all.o`, `build/original-build/original_build_manifest.json`
- `WORKSPACE_STATUS.txt`, `NEXT_STEPS.txt`, this checkpoint

## Next work

Continue state-6 state-8 handling and nonzero collision-helper response, then subtype 3 and remaining main branch. Continue targets across combat, animation, renderer, frontend, audio, runtime and executable layout instead of treating the environment work as representative of whole-game completion.

Whole-game decompilation remains active and incomplete.
