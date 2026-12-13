# Whole-game checkpoint 308 — CD38 action flags

Date: 2026-10-19  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Recovery increment

Recovered the `func_8004AFAC` block from `0x8004CD38` through the `0x8004CDE8` join in `research/player_combat_zero_target_cd38_action_flags.cpp`.

Gates, all required in order:

- Player float `+0x87D4 < 70.0` (`0x800F4B50`), player word `+0x87D8 == 0`, byte `+0x87AD == 0`, byte `+0xB36C != 2`.
- `self+0x90 > 50.0` (`0x800F4B44`) and player float `+0x87E0 > 25.0` (`0x800F4B04`).
- `IsCarriedObjWeapon__13CPlayerObject(r21-0x7890) == 0`, at the DOL call at `0x8004CDA4`.
- `DUN_RandomNumber(0, 1000) <= 3` (signed), at `0x8004CDB8`, and player word `+0x8738 & 0x10 == 0`.

On success: `r29 |= 0x00010000` (an `oris`). `r28` is unchanged.

Both call targets are decoded from the DOL `bl` instructions and asserted by the verifier, not taken from hand decoding. `IsCarriedObjWeapon` is not present in the local linker files, so its address rests on that decode.

## Verification

`tools/verify_player_combat_zero_target_cd38_action_flags.py` passes **18,000 pristine-DOL comparisons**, comparing the full 0x400-byte instance, `r28`/`r29`, and the number of calls to each intercepted function. The targeted batch brings the success path into coverage: 6,067 cases reach `IsCarriedObjWeapon`, 2,022 reach the random roll.

Intercepted dependencies, with arguments asserted in both executions:
- `IsCarriedObjWeapon__13CPlayerObject` at `0x800457A4`, receiving `r21-0x7890`, with deterministic return values.
- `DUN_RandomNumber__Fii` at `0x80004C18`, receiving `(0, 1000)`, with deterministic values including negatives.

Report: `build/research/player-combat-zero-target-cd38-action-flags-verification.json`

## Build and inventory

- `tools/build_original.py` and `tools/build_full_game_inventory.py` include the CD38 candidate.
- Original-source build succeeds.
- Kitchen render verification passes 1,536 cases.
- Inventory: 1,487 / 2,385 routines verified; 297,216 verified code bytes including SDK/runtime; 276,800 / 771,668 game-specific bytes (35.8703%); 543 assembly fallbacks (462,904 bytes); 355 SDK/runtime routines (172,972 bytes).
- 13-input reconciliation passes.

Path-level only: `func_8004AFAC` remains an assembly fallback; no routine or byte credit is added.

## Evidence hashes

- `research/player_combat_zero_target_cd38_action_flags.cpp`: `98F50E569E3C8D19447243F5593CF9EB5C9D0D8D0F6ACD2DC87BB2A310778229`
- `research/player_combat_zero_target_cd38_action_flags.ld`: `D560BB356420A0B63A0AACBED56E64753C58B873AEE6A9F56A7A8A8F8FC0022D`
- `tools/verify_player_combat_zero_target_cd38_action_flags.py`: `6291C20D5D575A521F699773DFE2979326384FE88DBD47AE5B55F0F141428408`
- `build/research/player-combat-zero-target-cd38-action-flags-verification.json`: `C755D3828D0CFD5E5C4C0656BDCFF80C75629E4192CADFF86EA6F152A62F7A70`
- `tools/build_original.py`: `786596CF8576EF501E8CF9260E8B2C272D5F0952C9FD2ADD3FF147D32F1FAA54`
- `tools/build_full_game_inventory.py`: `071D4016B9AE283A22D19DA49489DE2AC5329EC9873C029B4AFB6F0CDCC40201`
- `build/research/kitchen-render-verification.json`: `C91394F1C9C9AF68C36EEA33414B808955967BEDCD7A41E1720BB2D4CF323473`
- `build/original-build/original_recovered_all.o`: `1EFC3BF03A24EC2F70203D0595D5C36FE6400690FF4D3C0B29C2554B15824964`
- `build/original-build/original_build_manifest.json`: `21405670615A8093171D0963ECD85FA8532A1CD80C4F7E1457A650C635AC0C27`
- `research/FULL_GAME_PROGRESS.json`: `AF3B88D665F9553837EBF278CE7A7ABCDFF0D2CBD2C32BAF01997F49075E62D1`
- `research/FULL_GAME_PROGRESS.md`: `57A67B3D6413239DC01833D9E0A71782DB4C681D9C224592292C06EE4511C6F6`
- `research/MERGED_DECOMP_PROGRESS.json`: `FB9D65C17EDF61FAE7D688DFFB3E153510DE170044EC68F4C63F95F3731E8522`
- `research/MERGED_DECOMP_PROGRESS.md`: `B9D54ED72CAC088E82B53D5D0516C6484D3285029C1DBBBFF234FAEE9D459211`
- `BASELINE_MANIFEST.json` unchanged: `5764FB0D3B8000CF5251544E54F5D04BAF8DFD6786E89711D2A58DBF2E9ED154`

## Limits

- The original-source build is relocatable and **not a matching DOL**. No boot or gameplay validation was performed.
- The whole-game assignment **remains in progress**.

## Next work

- `0x8004CDE8`–`0x8004CE3C`: the `self+0x2DC` gate, the `player+0x87AE == 0x63` test, and the `func_8004577C` call that sets `r29 |= 0x10` or `r29 |= 0x20000` and clears `self+0x2DC`.
- `0x8004CE3C` onward: the `r22 & 1` gate and the `lhz self+0x48` target-index branch.
