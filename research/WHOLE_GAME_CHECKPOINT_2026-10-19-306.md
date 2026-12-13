# Whole-game checkpoint 306 — CC10 player-7 countdown and reroll

Date: 2026-10-19  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Recovery increment

Recovered the `func_8004AFAC` block from `0x8004CC10` through the `0x8004CCC8` join in `research/player_combat_zero_target_cc10_countdown_reroll.cpp`.

- If player byte `+0x87AF == 7`: `self+0x2C4` decreases by `1.0 / u8FramesPerSecond`, and is stored.
- If the stored countdown is `<= 0` (ordered comparison; NaN does not enter): `DUN_RandomNumber(0, 100)` is called, and `self+0x2C4 = roll / 100.0 + 1.0`. `r29 |= 0x00100000` (an `oris`, not `ori`).
- Otherwise the path falls through to `0x8004CCC8` unchanged.

Dependencies: `DUN_RandomNumber__Fii` (`0x80004C18`) is intercepted at the call boundary; arguments `(0, 100)` are asserted in both executions. `u8FramesPerSecond` is read from the verifier fixture.

## Verification

`tools/verify_player_combat_zero_target_cc10_countdown_reroll.py` passes **4,588 pristine-DOL comparisons**, comparing the full 0x400-byte instance, `r28`/`r29`, and the RNG call count (3,961 with no call, 627 with one). Cases include player bytes 7 and non-7, zero/negative/NaN/infinite countdowns, FPS 0 (infinite decrement) and large values.

Report: `build/research/player-combat-zero-target-cc10-countdown-reroll-verification.json`

An earlier draft used `ori` and failed with a 0x10 vs 0x00100000 `r29` difference; the verifier caught it, and the candidate was corrected.

## Build and inventory

- `tools/build_original.py` and `tools/build_full_game_inventory.py` include the CC10 candidate.
- Original-source build succeeds.
- Kitchen render verification passes 1,536 cases.
- Inventory: 1,487 / 2,385 routines verified; 297,216 verified code bytes including SDK/runtime; 276,800 / 771,668 game-specific bytes (35.8703%); 543 assembly fallbacks (462,904 bytes); 355 SDK/runtime routines (172,972 bytes).
- 13-input reconciliation passes.

Path-level only: `func_8004AFAC` remains an assembly fallback; no routine or byte credit is added.

## Evidence hashes

- `research/player_combat_zero_target_cc10_countdown_reroll.cpp`: `18ECBB13A82452A40C3735AFEAEF3D0A02B55BA73F422B367071129D52FFDC0B`
- `research/player_combat_zero_target_cc10_countdown_reroll.ld`: `D560BB356420A0B63A0AACBED56E64753C58B873AEE6A9F56A7A8A8F8FC0022D`
- `tools/verify_player_combat_zero_target_cc10_countdown_reroll.py`: `489718DDCD979BC42EC2D2CFB73953FC1BA9DBDA40E76236F6F7F7E78A390498`
- `build/research/player-combat-zero-target-cc10-countdown-reroll-verification.json`: `F42F1850FF63A6D0439ABB0E83FEB1AD1B9D9E0F7E8A1126939E826CBB554EC7`
- `tools/build_original.py`: `54B5636719BF552DCC302A34856D6F83F1AFF4F380A896D1750E13AACD150D6C`
- `tools/build_full_game_inventory.py`: `6A3E152F408C6C7414E56804416C2F77808448A5994342F08C87088115D1BDC0`
- `build/research/kitchen-render-verification.json`: `06400DC87CDFDD55E80043074620BDEED1D4C3B518CA76D5D6C31C4D9FABD09F`
- `build/original-build/original_recovered_all.o`: `2E5D16D70133078F0B5846C064294DE4BAC99BA24089A4C81B2BC8F3208181CD`
- `build/original-build/original_build_manifest.json`: `DABB22B4470F52DC9461DE1CA9F593F8F0CD8A2952A1690D0E040F139AE9882E`
- `research/FULL_GAME_PROGRESS.json`: `DDD3E82C900572B0FC81C66942D0DB5DD328F0BB36FB4B0CC53CB7BA5E3D7AC1`
- `research/FULL_GAME_PROGRESS.md`: `B014C900AF2F5392C2710930E09E569C907F93F4E0E256A634ED22A4C8A6FB34`
- `research/MERGED_DECOMP_PROGRESS.json`: `3D51EAB52151433FC89D2B89353A0814B55CC147FB1AF9184014C4B4EDB50504`
- `research/MERGED_DECOMP_PROGRESS.md`: `147D3A233A163F34BDC3EB6630831C07BD1B6D14847DE519FF6733E9C3BF68C9`
- `BASELINE_MANIFEST.json` unchanged: `5764FB0D3B8000CF5251544E54F5D04BAF8DFD6786E89711D2A58DBF2E9ED154`

## Limits

- The original-source build is relocatable and **not a matching DOL**. No boot or gameplay validation was performed.
- The whole-game assignment **remains in progress**.

## Next work

- `0x8004CCC8`–`0x8004CD38`: the `self+0x8C`-vs-`0x800F4AF8` gate, `self+0x30C`/`0x308` checks, and the `r28`/`r29` flag stores.
- `0x8004CD38`–`0x8004CDE8`: the `0xB36C` and `0x87AD` player gates against the `0x800F4B50` constant.
- Then the remainder of `func_8004AFAC` from `0x8004CDE8` onward.
