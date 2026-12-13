# Whole-game checkpoint 313 — D0EC countdown switch

Date: 2026-10-19  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Recovery increment

Recovered the `func_8004AFAC` block from `0x8004D0EC` through the `0x8004D1D8` join in `research/player_combat_zero_target_d0ec_countdown_switch.cpp`.

- If `self+0x30C == 0`: no change.
- If `player+0xB383 == 8`: the signed halfword `self+0x2F4` is handled as follows. Zero: store `1` to the global at `0x8017F108` and set the halfword to `-1`. Positive: decrement. Negative: no change.
- If `player+0xB383 == 1` and `player+0x87AE != 0x63`: call `func_8004577C(player+0x8770)`. If it returns nonzero, look up the object's property pointer (game global `0x801A5B44` -> `+0x2D87C` environment -> `env+0x3E40 + index*0x1BB0`) and, if the property subtype byte at `+0x85` is 2:
  - `r29 &= ~0x00100000`, `r29 &= ~0x00004000`, `r29 &= ~0x00080000`, `r28 |= 0x20`.

Other combinations: no change. The `rlwinm` masks were decoded from their MB/ME fields and checked against the verifier.

`func_8004577C` is decoded from the DOL `bl` at `0x8004D158` and asserted. The global pointer chain is supplied by the verifier fixture.

## Verification

`tools/verify_player_combat_zero_target_d0ec_countdown_switch.py` passes **9,450 pristine-DOL comparisons**, comparing the full 0x400-byte instance, `r28`/`r29`, the `0x8017F108` flag word, and the query call count. The query is reached in 3,606 cases.

A first run caught a missing `r28 |= 0x20` and a missing `r29 &= ~0x80000`. Both appear after the `0x8004D1B8` instructions I had not yet read. They are in the candidate now.

Report: `build/research/player-combat-zero-target-d0ec-countdown-switch-verification.json`

## Build and inventory

- `tools/build_original.py` and `tools/build_full_game_inventory.py` include the D0EC candidate.
- Original-source build succeeds.
- Kitchen render verification passes 1,536 cases.
- Inventory: 1,487 / 2,385 routines verified; 297,216 verified code bytes including SDK/runtime; 276,800 / 771,668 game-specific bytes (35.8703%); 543 assembly fallbacks (462,904 bytes); 355 SDK/runtime routines (172,972 bytes).
- 13-input reconciliation passes.

Path-level only: `func_8004AFAC` remains an assembly fallback; no routine or byte credit is added.

## Evidence hashes

- `research/player_combat_zero_target_d0ec_countdown_switch.cpp`: `1069ADBB21A53E6D2A7103CA8D71F02D250986FA648ECC442FB861064B85B18A`
- `tools/verify_player_combat_zero_target_d0ec_countdown_switch.py`: `DB2037A83FA1B103C96F459D1DE92349C9AFF746FB91A7ABEFDA0D032C57F1CA`
- `build/research/player-combat-zero-target-d0ec-countdown-switch-verification.json`: `624BD525499631C490C9C3C31A93189FA3C52788A92EB44C37306802B5B5F368`
- `tools/build_original.py`: `EE8D46F38DBAD979991AF543B77DA2039FDDB749103290C853946A72CCD1F400`
- `tools/build_full_game_inventory.py`: `D77B545341E7F80C92D8877312EBDB6429DA5E1539DA5875AE6E7203A551A041`
- `build/research/kitchen-render-verification.json`: `89015561E85CB1E5956F2626D1342DEE456CFE88B8EB5CC947BB91259DB27AE7`
- `build/original-build/original_recovered_all.o`: `3A40F52776EE672F635636D4665CAF5CF46F3254CA6DBAB677B98636A7B2AA30`
- `build/original-build/original_build_manifest.json`: `1FEA8B7B4516506EDE803826CA6160C6FA215B18D58C6586CEA073E58D4577D6`
- `research/FULL_GAME_PROGRESS.json`: `DABD8F746B418D2036EFC7AB2539C6ACEBA198DD4066076B30A7E2BB6AC1484C`
- `research/FULL_GAME_PROGRESS.md`: `618105EE4D945C267B40CC0DCD72A53F31105BF86B5AD1B757D8B6F7D78A4F77`
- `research/MERGED_DECOMP_PROGRESS.json`: `42B9F5E038CB61BB7A53724A4FEDE2950565734D5A305BE93440703CD5193BFF`
- `research/MERGED_DECOMP_PROGRESS.md`: `FC3C81C75A6F703ED3F52F93958D7AA2098498875D76BC68E445D28520A61670`
- `BASELINE_MANIFEST.json` unchanged: `5764FB0D3B8000CF5251544E54F5D04BAF8DFD6786E89711D2A58DBF2E9ED154`

## Limits

- The original-source build is relocatable and **not a matching DOL**. No boot or gameplay validation was performed.
- The whole-game assignment **remains in progress**.

## Next work

- `0x8004D1D8` onward: the `self+0x13A` halfword countdown and the `(r28 << 12 | r29 >> 20)` bit tests from `0x8004D1F0` into the `0x8004D250` join.
- `0x8004CF60`–`0x8004CFF8`: the MATHS angle block (shared with the 0x2F path).
