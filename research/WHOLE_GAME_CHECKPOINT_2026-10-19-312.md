# Whole-game checkpoint 312 — D000 frand-scale block

Date: 2026-10-19  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Recovery increment

Recovered the `func_8004AFAC` block from `0x8004D000` through the `0x8004D0EC` join in `research/player_combat_zero_target_d000_frand_scale.cpp`.

- If `self+0x300 == 0`: no change. Otherwise `r29 &= ~1`.
- If `self+0x2CC` is nonnegative or NaN: `self+0x2CC -= 1.0`.
- If negative, all of these must hold: `self+0x8C < 40.0`, `player+0x87D8 == 0`, `player+0xB36C != 2`, and `player+0x87AE == 0x63`. On that path `r29 |= 0x00040000`. Then if the halfword `player+0x873C` has bit `0x800`: `self+0x2CC = (DUN_frand() + 0.5) * (u8FramesPerSecond * 15.0)`.

`r28` is unchanged on every path.

The `DUN_frand` call target is decoded from the DOL `bl` at `0x8004D08C` and asserted by the verifier. It is intercepted at the call boundary, with its float return delivered in `FPR1`.

## Verification

`tools/verify_player_combat_zero_target_d000_frand_scale.py` passes **14,200 pristine-DOL comparisons**, comparing the full 0x400-byte instance, `r28`/`r29`, and the `DUN_frand` call count. The call is reached in 1,578 cases. A first pass caught two gates the initial reading had missed: the `player+0x87AE == 0x63` test and the `r29 |= 0x40000` store, both corrected in the candidate before the final run.

Report: `build/research/player-combat-zero-target-d000-frand-scale-verification.json`

## Build and inventory

- `tools/build_original.py` and `tools/build_full_game_inventory.py` include the D000 candidate.
- Original-source build succeeds.
- Kitchen render verification passes 1,536 cases.
- Inventory: 1,487 / 2,385 routines verified; 297,216 verified code bytes including SDK/runtime; 276,800 / 771,668 game-specific bytes (35.8703%); 543 assembly fallbacks (462,904 bytes); 355 SDK/runtime routines (172,972 bytes).
- 13-input reconciliation passes.

Path-level only: `func_8004AFAC` remains an assembly fallback; no routine or byte credit is added.

## Evidence hashes

- `research/player_combat_zero_target_d000_frand_scale.cpp`: `15D284DB9E0D5D69A564DA9FA8FA3E7FBBE1DA260B14A75D648E187D199CC0F7`
- `tools/verify_player_combat_zero_target_d000_frand_scale.py`: `C75A1E1500FB6E4765B2ABAB7E34E46CAAB692863CEA29BADE985223A7607D4B`
- `build/research/player-combat-zero-target-d000-frand-scale-verification.json`: `76093448B839511C6132D0FF0132C5210ECAF49B73C874722DC20193DB56808A`
- `tools/build_original.py`: `A2C0DC33F42E82C53E4411CAD4B846665DFF5AA1D7568838EAA5E4CF25E173EA`
- `tools/build_full_game_inventory.py`: `A6CFDD953F227BCCCE51A43899FDA027BCB3C41F13AEAE859AAD1EDE66514B98`
- `build/research/kitchen-render-verification.json`: `208E1615ECE0694697A6B86D7DB30C6A020CD4B25A0B10A656ABD4EB189C5917`
- `build/original-build/original_recovered_all.o`: `28A70BB823B935791497A93CAAE29C58D15B6E0667C83F972D2D76CA05A6A83D`
- `build/original-build/original_build_manifest.json`: `DAE720078825754F8634ECCA86473FEBFB44A948D8FB56ACB392CA498AB06CC0`
- `research/FULL_GAME_PROGRESS.json`: `ABC2B36E1BEDABB1AA56EBDC1080AB5992DD995FA1555416F97FB0910495C49E`
- `research/FULL_GAME_PROGRESS.md`: `39117C3C0E85BB0054FBEB9E91A81EF09DFEC5B01C2B6B25222AC9EA95D32A39`
- `research/MERGED_DECOMP_PROGRESS.json`: `8597AE6AB02D92E2746646B3427562375DA9ED884B6DE40EBA0D2D4FCD452C24`
- `research/MERGED_DECOMP_PROGRESS.md`: `D24926EE9247BFA282F8201D4366FD8B3C22806A5CCF301734D0C3926DA455EE`
- `BASELINE_MANIFEST.json` unchanged: `5764FB0D3B8000CF5251544E54F5D04BAF8DFD6786E89711D2A58DBF2E9ED154`

## Limits

- The original-source build is relocatable and **not a matching DOL**. No boot or gameplay validation was performed.
- The whole-game assignment **remains in progress**.

## Next work

- `0x8004D0EC`–`0x8004D1D8`: the `self+0x30C` gate and its `player+0x83B3 == 8` branch with `self+0x2F4` halfword countdown and the `0x8017F108` global store.
- `0x8004CF60`–`0x8004CFF8`: the `MATHS_GetXZAngleOfVec` / `MATHS_XZAngleToNormalisedVec` angle block (shared by the 0x2F path).
