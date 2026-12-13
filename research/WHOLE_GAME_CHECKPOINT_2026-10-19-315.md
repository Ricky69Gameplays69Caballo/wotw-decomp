# Whole-game checkpoint 315 — D258 query flags

Date: 2026-10-19  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Recovery increment

Recovered the `func_8004AFAC` block from `0x8004D258` through the `0x8004D320` join in `research/player_combat_zero_target_d258_query_flags.cpp`.

- If `r29 & 0x4000`: when the signed halfword `self+0x13A <= 0`, store `1` to the word at `self+0x13C`; otherwise clear `r29 & 0x4000`.
- Else if `self+0x13C != 0`:
  - `func_8004577C(player+0x8770) != 0`: `r29 |= 0x00100000`.
  - else if `IsCarriedObjWeapon(player+0x8770) != 0`: `r29 |= 0x20 | 0x80 | 0x40`.
  - in either case, and when neither call succeeds, `self+0x13C` is cleared to 0.
- Otherwise no change.

`r28` is unchanged. Both call targets are decoded from the DOL `bl` instructions at `0x8004D2B0` and `0x8004D2DC`, and the verifier asserts them. Note that this block passes `player+0x8770` to `IsCarriedObjWeapon`, not the `r21`-based pointer used by the CD38 block.

## Verification

`tools/verify_player_combat_zero_target_d258_query_flags.py` passes **7,384 pristine-DOL comparisons**, comparing the full 0x400-byte instance, `r28`/`r29`, and both call counts. `func_8004577C` is reached in 7,384 - 2,691 = 4,693 cases with a nonzero result; `IsCarriedObjWeapon` is reached in 7,384 cases split 4,236 / 3,148 between zero and nonzero results.

Report: `build/research/player-combat-zero-target-d258-query-flags-verification.json`

## Build and inventory

- `tools/build_original.py` and `tools/build_full_game_inventory.py` include the D258 candidate.
- Original-source build succeeds.
- Kitchen render verification passes 1,536 cases.
- Inventory: 1,487 / 2,385 routines verified; 297,216 verified code bytes including SDK/runtime; 276,800 / 771,668 game-specific bytes (35.8703%); 543 assembly fallbacks (462,904 bytes); 355 SDK/runtime routines (172,972 bytes).
- 13-input reconciliation passes.

Path-level only: `func_8004AFAC` remains an assembly fallback; no routine or byte credit is added.

## Evidence hashes

- `research/player_combat_zero_target_d258_query_flags.cpp`: `6C560844ABFD833B0BCE78D01E89489F5B8F6ED00B6A10A82854E1B13D9684C4`
- `tools/verify_player_combat_zero_target_d258_query_flags.py`: `CD3375AEAA2B2EE864ED3A73AA8E8FEFB93822E6F39B7F0D392D3D372117CFEE`
- `build/research/player-combat-zero-target-d258-query-flags-verification.json`: `E5F4EB631912E6E4C257D64335670CC31E727AAC76B3E5D738433AA1C1F877F0`
- `tools/build_original.py`: `DECA57B91FAEDFA4F4CD3BD95CA992FF40E00711BEF89057F39407233C64824D`
- `tools/build_full_game_inventory.py`: `475C0C7EDCFF35A695F6C453B84ABBB168DE9F2BF491D2285CA46D9F3B610EE9`
- `build/research/kitchen-render-verification.json`: `7C7F449781F1D9EBBBD46C17D8CC3A224DD587AA32807A5060508507F3E2C9EA`
- `build/original-build/original_recovered_all.o`: `F1C8BACD148707541C2D83A2CB52614084DF16ADAF9423FD44A12606360DC83E`
- `build/original-build/original_build_manifest.json`: `0C22D03FB6187C3C215829703962E0A1B5B8988FDFBC461C8A3D88B8993665BE`
- `research/FULL_GAME_PROGRESS.json`: `367103B802630365F903D71EA7E04EC2219E1E2847D9DA663CDFEC53B9E9E75E`
- `research/FULL_GAME_PROGRESS.md`: `83801CE99617D61423758C183443D059AD2E42582148A84445C521D7BEFB77E0`
- `research/MERGED_DECOMP_PROGRESS.json`: `7A73BC68B797D3DF808AA250E1E212C664193A36F5398F0B366ADBD81C8BA4E6`
- `research/MERGED_DECOMP_PROGRESS.md`: `0C02CF8254B60ADED708628538533DB94E7099EE0E42350C39C10CDBAC02CA75`
- `BASELINE_MANIFEST.json` unchanged: `5764FB0D3B8000CF5251544E54F5D04BAF8DFD6786E89711D2A58DBF2E9ED154`

## Limits

- The original-source build is relocatable and **not a matching DOL**. No boot or gameplay validation was performed.
- The whole-game assignment **remains in progress**.

## Next work

- `0x8004D320` onward: the `r29 >> 19` / `r28 << 13` bit-19 test writing `self+0x2A` through `0x8004D378`, the `r21 - 0x78C4` halfword `0x0100` clear, the `MATHS_VectorMagnitude` call at `0x8004D390`, and the `r14`/`0x74(r1)` branch at `0x8004D39C`.
- `0x8004CF60`–`0x8004CFF8`: the MATHS angle block shared with the 0x2F path.
