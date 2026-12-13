# Whole-game checkpoint 309 — CDE8 stored flag

Date: 2026-10-19  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Recovery increment

Recovered the `func_8004AFAC` block from `0x8004CDE8` through the `0x8004CE3C` join in `research/player_combat_zero_target_cde8_stored_flag.cpp`.

- If `self+0x2DC` is zero: no change.
- Otherwise, if player byte `+0x87AE == 0x63`: clear `self+0x2DC` and set `r29 |= 0x00020000`.
- Otherwise call `func_8004577C(player+0x8770)`:
  - result zero: clear `self+0x2DC` and set `r29 |= 0x00020000`;
  - result nonzero: set `r29 |= 0x00100000` and keep `self+0x2DC`.

`r28` is unchanged on every path.

The call target is decoded from the DOL `bl` at `0x8004CE0C` and asserted by the verifier. `func_8004577C` is intercepted at the call boundary with its object pointer asserted.

## Verification

`tools/verify_player_combat_zero_target_cde8_stored_flag.py` passes **960 pristine-DOL comparisons**, comparing the full 0x400-byte instance, `r28`/`r29`, and the query call count. The query is reached in 600 cases; the others short-circuit on the zero flag or the `0x63` byte. Stored values cover 0, 1, `0xFFFFFFFF`, and `0x80000000`; the player byte covers `0x63`, its neighbors, zero, and random values.

Report: `build/research/player-combat-zero-target-cde8-stored-flag-verification.json`

## Build and inventory

- `tools/build_original.py` and `tools/build_full_game_inventory.py` include the CDE8 candidate.
- Original-source build succeeds.
- Kitchen render verification passes 1,536 cases.
- Inventory: 1,487 / 2,385 routines verified; 297,216 verified code bytes including SDK/runtime; 276,800 / 771,668 game-specific bytes (35.8703%); 543 assembly fallbacks (462,904 bytes); 355 SDK/runtime routines (172,972 bytes).
- 13-input reconciliation passes.

Path-level only: `func_8004AFAC` remains an assembly fallback; no routine or byte credit is added.

## Evidence hashes

- `research/player_combat_zero_target_cde8_stored_flag.cpp`: `5F5609057CC80A0EA4C1742760940E8852F43702F59222B1BBDB8541D8DDBE49`
- `research/player_combat_zero_target_cde8_stored_flag.ld`: `D560BB356420A0B63A0AACBED56E64753C58B873AEE6A9F56A7A8A8F8FC0022D`
- `tools/verify_player_combat_zero_target_cde8_stored_flag.py`: `7282ADF19E4A2C3372BC5825B42F41A3FF7C1BD98D74FAF91B0EFD7DD7303752`
- `build/research/player-combat-zero-target-cde8-stored-flag-verification.json`: `2A5C4A3F3FE79C14F68B7D27E56431B3EABCF5EE2DC6C028AB773B7AD03E229D`
- `tools/build_original.py`: `AA7030042963E8BE214BA70894038542B7A327065E132F5B87707F6C42D94173`
- `tools/build_full_game_inventory.py`: `BF5A6866F00AF9D412D79A7128D47260DD7F789B7FB75B19BE57B48EEC59BFBE`
- `build/research/kitchen-render-verification.json`: `BC7CEFADBDE074914AB353CA0A54B12D229CA7F0D91DC35400FB87395AE61B03`
- `build/original-build/original_recovered_all.o`: `4C54C7C28A15F24B4619B682547B1A1BDF66D9F2D1D9F9E329AC15D3E8FC0272`
- `build/original-build/original_build_manifest.json`: `C572A0612B957B70ECF0B0CC8706805DEAF5E3E77BA18E002B9C9566572E276B`
- `research/FULL_GAME_PROGRESS.json`: `730D7178E0050765835A72C61FF9D0BF07B5A4301106DAB9C7E82F7CC4C848B9`
- `research/FULL_GAME_PROGRESS.md`: `7AB3CFF746156A2247DDFF4CC92B7A375D8314AEFBDC3FD401C436EEB4FD9E7F`
- `research/MERGED_DECOMP_PROGRESS.json`: `AE6373CC03C59C6F11BE0ADB9C13D988ED03CC3841F52A96F0D85D74EC01CCB2`
- `research/MERGED_DECOMP_PROGRESS.md`: `7A20D45A9500AA8A46F9AEC11551BC294D27AA7E07F8595184B3FF4CB2D06517`
- `BASELINE_MANIFEST.json` unchanged: `5764FB0D3B8000CF5251544E54F5D04BAF8DFD6786E89711D2A58DBF2E9ED154`

## Limits

- The original-source build is relocatable and **not a matching DOL**. No boot or gameplay validation was performed.
- The whole-game assignment **remains in progress**.

## Next work

- `0x8004CE3C` onward: the `r22 & 1` gate (`andi.` at `0x8004CE3C`), the `lhz self+0x48` stored target index check against `-1`, and the branch into `0x8004CEB4`.
