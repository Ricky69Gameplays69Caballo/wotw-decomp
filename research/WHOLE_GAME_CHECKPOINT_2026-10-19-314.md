# Whole-game checkpoint 314 — D1D8 countdown and r29 bit tests

Date: 2026-10-19  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Recovery increment

Recovered the `func_8004AFAC` block from `0x8004D1D8` through the `0x8004D258` join in `research/player_combat_zero_target_d1d8_countdown_bits.cpp`.

- The signed halfword `self+0x13A` is decremented when positive.
- If any of `r29` bits `0x00100000`, `0x40`, `0x80`, or `0x20` is set, `self+0x13A` is then stored as `0x14`. The four `rlwinm`/`srwi` tests in the asm each extract one of these bits, and all branch to the same store.

`r28` and `r29` are unchanged. No calls are made on this path.

## Verification

`tools/verify_player_combat_zero_target_d1d8_countdown_bits.py` passes **5,152 pristine-DOL comparisons**, comparing the full 0x400-byte instance and returned `r28`/`r29`. The 16 combinations of the four decisive bits are each covered, with the other bits randomized and countdowns from 0 to negative and large values.

Report: `build/research/player-combat-zero-target-d1d8-countdown-bits-verification.json`

## Build and inventory

- `tools/build_original.py` and `tools/build_full_game_inventory.py` include the D1D8 candidate.
- Original-source build succeeds.
- Kitchen render verification passes 1,536 cases.
- Inventory: 1,487 / 2,385 routines verified; 297,216 verified code bytes including SDK/runtime; 276,800 / 771,668 game-specific bytes (35.8703%); 543 assembly fallbacks (462,904 bytes); 355 SDK/runtime routines (172,972 bytes).
- 13-input reconciliation passes.

Path-level only: `func_8004AFAC` remains an assembly fallback; no routine or byte credit is added.

## Evidence hashes

- `research/player_combat_zero_target_d1d8_countdown_bits.cpp`: `6B3BEF32D4D20CE92BEEB515A1B4A18CC23B9B8F8674577B94CD5016189E3647`
- `tools/verify_player_combat_zero_target_d1d8_countdown_bits.py`: `8A1929E6C29A18A7965E9B02092DAC09A9F79200A1B55E9A388A0BA79C96FE14`
- `build/research/player-combat-zero-target-d1d8-countdown-bits-verification.json`: `828527C73DB21A6E46CD05DFCE63C68E9760718E9D61BFA6BFF7E442931A7C20`
- `tools/build_original.py`: `BB743CC91A15F27EA71B8F1F98BAD06202B34862E5E462BB6F35D63F4793F7F1`
- `tools/build_full_game_inventory.py`: `7A30521A1D926162905EFD0AFF2BCD615C99E40159EC0B26A4DC2C62A1EB871D`
- `build/research/kitchen-render-verification.json`: `6E4376EE9DE7BA3DD9A1FF947EC0ACE3A2D4E9FA5CA226B62AAE9E2A04F61FC8`
- `build/original-build/original_recovered_all.o`: `8DB4E15D66B6E34E9DCCEF68257D4EF4A3BC7672E6D5A10433E33F22AB324DF7`
- `build/original-build/original_build_manifest.json`: `A48A6595EB34618225D06BA308803CEFDAEE5279D11B2AEFC7EEC62B6EE05AC2`
- `research/FULL_GAME_PROGRESS.json`: `1D8BF5A89A4AEBFC7802C5BC1595B73FDD5C283FBB37A0A796B436B77C220801`
- `research/FULL_GAME_PROGRESS.md`: `A672588C648987947CD4625115065990074E6932D91407B18A2286E9AA6F894E`
- `research/MERGED_DECOMP_PROGRESS.json`: `3456F0EC9F46E15DD26BCD4B59235EB103000266CC4D5B90C1B33A5DFC12D630`
- `research/MERGED_DECOMP_PROGRESS.md`: `6100891D549B28EAC7E1C2009CC4CE14745E554024839EB0C14E763EFA6BD633`
- `BASELINE_MANIFEST.json` unchanged: `5764FB0D3B8000CF5251544E54F5D04BAF8DFD6786E89711D2A58DBF2E9ED154`

## Limits

- The original-source build is relocatable and **not a matching DOL**. No boot or gameplay validation was performed.
- The whole-game assignment **remains in progress**.

## Next work

- `0x8004D258` onward: the `r29 bit 14` (`0x4000`) test, `self+0x13A` positive gate with the `0x8004D290` value-1 path, the `self+0x13C` gate and `func_8004577C` / `IsCarriedObjWeapon` calls that set `r29` bits `0x10` and `0x20` (through `0x8004D318`), and the `0x8004D320` join.
- `0x8004CF60`–`0x8004CFF8`: the MATHS angle block (shared with the 0x2F path).
