# Whole-game checkpoint 304 — CBA0 timer decay

Date: 2026-10-19  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Recovery increment

Recovered the positive action-timer decay path of `func_8004AFAC` from `0x8004CBA0` to the `0x8004CC10` join in `research/player_combat_zero_target_cba0_timer_decay.cpp`.

- Timer at `self+0x14` greater than `0.0` is decremented by `1.0` and stored.
- If the decremented value is still greater than `0.0`, `r29 |= 0x800` when `self[0x41] == 1`; no clear.
- Otherwise `r29 |= 0x1000` when `self[0x41] == 1`, and `self[0x41]` is cleared to 0.
- Timer not greater than `0.0`: no change.

The path makes no calls. The preceding CA40–CBA0 block (rand rolls, `u8FramesPerSecond`, `DUN_RandomNumber`) was not recovered in this checkpoint; it was judged too large for this step, so this checkpoint takes the simpler segment instead.

## Verification

`tools/verify_player_combat_zero_target_cba0_timer_decay.py` passes **4,180 pristine-DOL comparisons**. Each compares the full 0x400-byte instance and returned `r28`/`r29`. Cases include zeros, `±1.0`-neighbor floats, subnormals, NaN, infinities, flag values 0/1/2/0xFF, and randomized memory.

Report: `build/research/player-combat-zero-target-cba0-timer-decay-verification.json`

## Build and inventory

- `tools/build_original.py` and `tools/build_full_game_inventory.py` include the CBA0 candidate.
- Original-source build succeeds.
- Kitchen render verification passes 1,536 cases.
- Inventory: 1,487 / 2,385 routines verified; 297,216 verified code bytes including SDK/runtime; 276,800 / 771,668 game-specific bytes (35.8703%); 543 assembly fallbacks (462,904 bytes); 355 SDK/runtime routines (172,972 bytes).
- 13-input reconciliation passes.

Path-level only: `func_8004AFAC` remains an assembly fallback; no routine or byte credit is added.

## Evidence hashes

- `research/player_combat_zero_target_cba0_timer_decay.cpp`: `63F121C69479C49EA732CBF6BD978F25010C07839FE7FF7905A0A0B2B219A2EE`
- `research/player_combat_zero_target_cba0_timer_decay.ld`: `D560BB356420A0B63A0AACBED56E64753C58B873AEE6A9F56A7A8A8F8FC0022D`
- `tools/verify_player_combat_zero_target_cba0_timer_decay.py`: `C8AD34511094B0F5C2FA1F008BAA9E95272FB155B7CDCD88540137F7F7A9209A`
- `build/research/player-combat-zero-target-cba0-timer-decay-verification.json`: `268FB4233D65D673602F09B3D773DAFE17A735C4FE24859B34DF6BF24234FD55`
- `tools/build_original.py`: `E180624C154D53553735658912FC0EAC72DE5F307B39531AE2E110F42BDEE0AF`
- `tools/build_full_game_inventory.py`: `DE949D2CBE0A232FD0CD59F3BB4627E702764408CFD7DEF67F23ACD2A837BE07`
- `build/research/kitchen-render-verification.json`: `8B87A1713EA8BD36C21A2AD5EEB7569114E3F9E94DC4D7A52A624318EA6B4A60`
- `build/original-build/original_recovered_all.o`: `ED039EDB3C9334C3B12BCC705765B1C9817ED540C338E0A4900D7A9E12B91ECF`
- `build/original-build/original_build_manifest.json`: `BD9BC6E194A902388512F6DCBC6C26D223FE35CC4FCB4CC865BE65DF3E4CBC28`
- `research/FULL_GAME_PROGRESS.json`: `892949CD52C35D838988E06C8F8C6C3EB7BF244436F654A1B055282365963792`
- `research/FULL_GAME_PROGRESS.md`: `466CDC5E1D21137B50B125DE95B7D6FC6D803758F709B4779D281A174AFB86DE`
- `research/MERGED_DECOMP_PROGRESS.json`: `0223852DBC3A415F9FA657473D0C553DA49FE8691F6FD2595A7955FFDF27C499`
- `research/MERGED_DECOMP_PROGRESS.md`: `7B1EA8DA54EF5B4BC7CBFFD8D0EF97B8D44C562C07247A543854185356A8BDE4`
- `BASELINE_MANIFEST.json` unchanged: `5764FB0D3B8000CF5251544E54F5D04BAF8DFD6786E89711D2A58DBF2E9ED154`

## Limits

- The original-source build is relocatable and **not a matching DOL**. No boot or gameplay validation was performed.
- The whole-game assignment **remains in progress**.

## Next work

- The CA40–CBA0 block: table-byte gate (`0x8017D03C`), flag `0x41`, `0x8C` threshold, rand-based timer reroll with `u8FramesPerSecond` (`0x8004CA70`–`0x8004CB64`). Recover it as a separate path with the `rand` interception used in C8B4.
- After it, the CC10 block: player byte `0x87AF == 7` countdown at `0x2C4` using `DUN_RandomNumber`, then the `0x8C`/`0x30C`/`0x308` and `0x87AD`/`0xB36C` gates.
