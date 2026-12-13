# Whole-game checkpoint 317 — D378 magnitude operands

Date: 2026-10-19  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Recovery increment

Recovered the `func_8004AFAC` block from `0x8004D378` through the `0x8004D3FC` join in `research/player_combat_zero_target_d378_magnitude_operands.cpp`. The block produces the operands `f31` and `f30` that feed the `0x8004D3FC` comparison.

- Clears bit `0x100` of the global halfword at `r21-0x78C4`.
- `f31 = MATHS_VectorMagnitude(stack+8)`, with `f30` initialized from `0x800F4B5C`.
- If `r14 != 0` and the stack word at `0x74(r1)` is nonzero: `f31 = (f31 - player+0xAFD0) - global(r21-0x5030)`; then `f30` is `0x800F4B3C` if `IsCarriedObjWeapon(player+0x8770) == 0`, otherwise `0x800F4B40` if the stack word at `0x78(r1)` is nonzero, else `0x800F4B60`.

`r28` and `r29` are unchanged. The decisions at `0x8004D3FC` (comparison and the `0x8004D614` / `0x8004D408` split) are outside this claim.

Both call targets are decoded from the DOL: `MATHS_VectorMagnitude` at `0x800037C0` (via the `bl` at `0x8004D390`) and `IsCarriedObjWeapon` at `0x800457A4` (via the `bl` at `0x8004D3C8`).

## Verification

`tools/verify_player_combat_zero_target_d378_magnitude_operands.py` passes **5,200 pristine-DOL comparisons**, comparing the full 0x400-byte instance, the global halfword, `r28`/`r29`, the `f31` and `f30` bit patterns, and both call counts. `MATHS_VectorMagnitude` runs in every case; `IsCarriedObjWeapon` in 1,596 cases. Inputs cover the r14 and stack-word gates, global and player float edge values (NaN, infinities, zeros, negatives), and the carry result.

A first run failed because the verifier did not set `r21`, so the global reads went unmapped. It was fixed in the verifier. Separately, the candidate had the call-site address instead of the decoded `MATHS_VectorMagnitude` target. That is corrected to `0x800037C0`.

Report: `build/research/player-combat-zero-target-d378-magnitude-operands-verification.json`

## Build and inventory

- `tools/build_original.py` and `tools/build_full_game_inventory.py` include the D378 candidate.
- Original-source build succeeds.
- Kitchen render verification passes 1,536 cases.
- Inventory: 1,487 / 2,385 routines verified; 297,216 verified code bytes including SDK/runtime; 276,800 / 771,668 game-specific bytes (35.8703%); 543 assembly fallbacks (462,904 bytes); 355 SDK/runtime routines (172,972 bytes).
- 13-input reconciliation passes.

Path-level only: `func_8004AFAC` remains an assembly fallback; no routine or byte credit is added.

## Evidence hashes

- `research/player_combat_zero_target_d378_magnitude_operands.cpp`: `5437028843A711DFBAF164F79DF4CD37BF205BB8A28E14637DDC4C0EB83D4BFF`
- `tools/verify_player_combat_zero_target_d378_magnitude_operands.py`: `AD344E7645413EB53DE65159A66DFC10F0AAF6E5341769E6263DCE4032418809`
- `build/research/player-combat-zero-target-d378-magnitude-operands-verification.json`: `DDD2029F0512B218C7B6473ACC54A94C859004678A20E5852F3457E080BE0A3F`
- `tools/build_original.py`: `0E5C924652E12B5B4F564C9CB1E8364F76A6A25F955E418EAA0BF36AE09CFF15`
- `tools/build_full_game_inventory.py`: `227D28A2FDC47DC1978AA99660230936507B077E1AEC74ACEAC7F35B73CAA807`
- `build/research/kitchen-render-verification.json`: `D330614C294D9E6C2810604D4AF719C9A7E84C175C2F36F47DDF6F2513954412`
- `build/original-build/original_recovered_all.o`: `B32541B34BAC99EEA3707E1080547787EA2410017507E7D2043891BB7BE18E87`
- `build/original-build/original_build_manifest.json`: `B44DB28620699D590EAC56C7C3DE41F129C8E21243F2C047B9DBC3BD6E2FE12F`
- `research/FULL_GAME_PROGRESS.json`: `D170605C43E65E2EA867AA8421BB74AE1EDF99BA0BFA0C65D4D8AE5A94329709`
- `research/FULL_GAME_PROGRESS.md`: `7903C54DFE66918DA8376C83ECDD8CA56B7D70EB19494BBEF5E57EBE53BF5158`
- `research/MERGED_DECOMP_PROGRESS.json`: `695E45A18DCF5DDC4441DEE708DEBAAEED5F802DFC9D7F4CFD8E9E90FF0B297E`
- `research/MERGED_DECOMP_PROGRESS.md`: `93E39D6ED32AC99494B06A04491124C9C6528984235CC49599021653641CD9A2`
- `BASELINE_MANIFEST.json` unchanged: `5764FB0D3B8000CF5251544E54F5D04BAF8DFD6786E89711D2A58DBF2E9ED154`

## Limits

- The original-source build is relocatable and **not a matching DOL**. No boot or gameplay validation was performed.
- The whole-game assignment **remains in progress**.

## Next work

- `0x8004D3FC` onward: the `f31 <= f30` split (the `cror`/`bns` at `0x8004D400`). The fallthrough at `0x8004D408` writes a zero vector to `r20`, then `IsCarriedObjWeapon` (`0x8004D428`) and the `0x2FC` float accumulator with `u8FramesPerSecond`. The `bns` target `0x8004D614` is the other branch.
- `0x8004CF60`–`0x8004CFF8`: the MATHS angle block shared with the 0x2F path.
