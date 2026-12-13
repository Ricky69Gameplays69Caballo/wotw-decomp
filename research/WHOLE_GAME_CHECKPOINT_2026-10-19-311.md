# Whole-game checkpoint 311 — CEBC player countdown

Date: 2026-10-19  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Recovery increment

Recovered the `func_8004AFAC` block from `0x8004CEBC` through its two joins, `0x8004CF60` and `0x8004D000`, in `research/player_combat_zero_target_cebc_countdown.cpp`.

- Player byte `+0x8740 != 0x2F`: no change; route to `0x8004D000`.
- Player byte `+0x8740 == 0x2F`:
  - If the signed halfword `self+0x58` is `<= 0`: toggle `self+0x5A` (`1 - x`), call `DUN_RandomNumber(50, 100)`, and store `(int16)((u8FramesPerSecond * roll) / 100.0f)` (truncated) to `self+0x58`.
  - Then decrement the halfword at `self+0x58`, and route to `0x8004CF60`.

`r28` and `r29` are unchanged. The DUN call is intercepted with arguments `(50, 100)` asserted in both executions.

## Verification

`tools/verify_player_combat_zero_target_cebc_countdown.py` passes **6,176 pristine-DOL comparisons**, comparing the full 0x400-byte instance and `r28`/`r29`, and the DUN call count. Both joins are reached: 1,808 cases to `0x8004CF60` and 4,368 to `0x8004D000`. The reroll is taken in 983 cases. Countdown values cover 0, 1, -1, `0x7FFF`, `0x8000`, `0xFFFE`, and random halfwords; the toggle covers 0/1/2/0xFF; FPS covers 0, 1, 30, 60, 255, `0x01000000`, `0xFFFFFFFF`; rolls include 0, 50, 75, 99, 100, 123, and `0xFFFFFFFF`.

Report: `build/research/player-combat-zero-target-cebc-countdown-verification.json`

## Build and inventory

- `tools/build_original.py` and `tools/build_full_game_inventory.py` include the CEBC candidate.
- Original-source build succeeds.
- Kitchen render verification passes 1,536 cases.
- Inventory: 1,487 / 2,385 routines verified; 297,216 verified code bytes including SDK/runtime; 276,800 / 771,668 game-specific bytes (35.8703%); 543 assembly fallbacks (462,904 bytes); 355 SDK/runtime routines (172,972 bytes).
- 13-input reconciliation passes.

Path-level only: `func_8004AFAC` remains an assembly fallback; no routine or byte credit is added.

## Evidence hashes

- `research/player_combat_zero_target_cebc_countdown.cpp`: `A9B6FE2CA35B2BD81FD038BE10EB6DFCE6767633D54D85E52BB6559F7E7E39F3`
- `tools/verify_player_combat_zero_target_cebc_countdown.py`: `C6085707F4F32C0D01A098CF7D01743868151C56105B38EA1D75EEFEE6831811`
- `build/research/player-combat-zero-target-cebc-countdown-verification.json`: `3C7196E5D316E8996E0336FC5FBC0240262B0E61A8BC7AB0383791B0DAD56F82`
- `tools/build_original.py`: `E530B45644A65CCD5CD63A53FFB85A94889E9BF8A620CA477F3867C9585E3C43`
- `tools/build_full_game_inventory.py`: `1B23ED44D017455DC04F055B51671CF96F8E3FFA09750F3083A22221D00C197A`
- `build/research/kitchen-render-verification.json`: `E509537B65DC7D22B2A57E30E7A6B399CAF04DC20E8A5C65C2DDCC8E28E13542`
- `build/original-build/original_recovered_all.o`: `2F236E1C13CF646B2EDFE0C7D62A890D9688080C9E2D7B4B61459D9FA257CD7A`
- `build/original-build/original_build_manifest.json`: `AB40974F166DE6E42BBD64B6AE168B51AFEF810D78A461013CCFD51AD33E4CDC`
- `research/FULL_GAME_PROGRESS.json`: `35105B2EB06CE341D9E3C0E3F66AAA1481D8B469C5BD3CAD81B70A35C05900C3`
- `research/FULL_GAME_PROGRESS.md`: `4F193495F215EE00121688FE23C723FAF360FD33C5C390FE63323718DB9B2B86`
- `research/MERGED_DECOMP_PROGRESS.json`: `33861BA17FA5B63FB8BA6A1D6F2064B0B16FC1C9CF52CB958A8CD08B19CBDCF0`
- `research/MERGED_DECOMP_PROGRESS.md`: `98897FB8FDA0576C5F77DF605E5725D5974C1586440B40E275BA16C8355492CB`
- `BASELINE_MANIFEST.json` unchanged: `5764FB0D3B8000CF5251544E54F5D04BAF8DFD6786E89711D2A58DBF2E9ED154`

## Limits

- The original-source build is relocatable and **not a matching DOL**. No boot or gameplay validation was performed.
- The whole-game assignment **remains in progress**.

## Next work

- `0x8004CF60`–`0x8004CFF8` (shared by the 0x2F path): the `MATHS_GetXZAngleOfVec` call, the `u8FramesPerSecond` float angle adjustment and `MATHS_XZAngleToNormalisedVec` call.
- `0x8004D000` onward: the `self+0x300` nonzero gate, the `self+0x2CC`/`0x8C`/`0x90` float gates, and the player `0x87D8`/`0xB36C` checks.
