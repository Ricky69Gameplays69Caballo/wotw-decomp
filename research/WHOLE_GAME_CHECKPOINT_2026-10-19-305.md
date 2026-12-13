# Whole-game checkpoint 305 — CA30 table/reroll gate

Date: 2026-10-19  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Recovery increment

Recovered the `func_8004AFAC` block from the `0x8004CA30` join to `0x8004CBA0` in `research/player_combat_zero_target_ca30_reroll_gate.cpp`.

- Stack word at `0x8C(r1)` indexes `0x8017D03C`; the byte at `+0xB` must be nonzero to continue.
- `self[0x41]` must be 0 and `self[0x8C] < 30.0`.
- First `rand()` roll (mod 100, signed byte) against `self[0x2E2]` (halved when global `r21-0x7828` is nonzero).
- Pass: `self[0x41] = 1`, `r29 |= 0x400`, second `rand()` mod 50 plus `self[0x2E3]`, divided by 1.5, clamped to at least 30.0, then multiplied by `u8FramesPerSecond / 30.0` and stored to `self[0x14]`.
- Fail: `self[0x41] = 2` and `self[0x14] = (float)(2 * u8FramesPerSecond)`.

Dependencies: `rand` (`0x800827AC`) intercepted at the call boundary; the stack word, global, and table byte are supplied as verifier inputs. The following CBA0 timer-decay block was verified separately in checkpoint 304.

## Verification

`tools/verify_player_combat_zero_target_ca30_reroll_gate.py` passes **4,756 pristine-DOL comparisons**, comparing the full 0x400-byte instance, `r28`/`r29`, and the rand draw count. Draw histogram: 4,327 with no draws, 165 with one (failed roll), 264 with two (reroll stored). Cases include NaN, infinities, the 30.0 clamp boundary, flag values 0/1/2/0xFF, global zero and nonzero, and table bytes 0/1/0x80.

Report: `build/research/player-combat-zero-target-ca30-reroll-gate-verification.json`

## Build and inventory

- `tools/build_original.py` and `tools/build_full_game_inventory.py` include the CA30 candidate.
- Original-source build succeeds.
- Kitchen render verification passes 1,536 cases.
- Inventory: 1,487 / 2,385 routines verified; 297,216 verified code bytes including SDK/runtime; 276,800 / 771,668 game-specific bytes (35.8703%); 543 assembly fallbacks (462,904 bytes); 355 SDK/runtime routines (172,972 bytes).
- 13-input reconciliation passes.

Path-level only: `func_8004AFAC` remains an assembly fallback; no routine or byte credit is added.

## Evidence hashes

- `research/player_combat_zero_target_ca30_reroll_gate.cpp`: `5CD4F6242B1CC87C504780A5D5913495B7EB855523A8CAA4B153982055EDC981`
- `research/player_combat_zero_target_ca30_reroll_gate.ld`: `D560BB356420A0B63A0AACBED56E64753C58B873AEE6A9F56A7A8A8F8FC0022D`
- `tools/verify_player_combat_zero_target_ca30_reroll_gate.py`: `E06A101FD2F3F15EFCB6DE5CE909B8874A8DBA780BAB943319852BA93AEE3B5F`
- `build/research/player-combat-zero-target-ca30-reroll-gate-verification.json`: `973CD3CCC6BDBFBC13AF48D59FE6FF6CB80003BE452208F84B74EA1648CEFCD9`
- `tools/build_original.py`: `F10353BFFD4BB0565FDC1727FFEAE1E0B5B7D932BA364AE6517346E70B7DD6A1`
- `tools/build_full_game_inventory.py`: `67A0A73FB98F8AEDD69D1F20D8600840705E96AFAE732D60D46CF1F8C6DE5612`
- `build/research/kitchen-render-verification.json`: `CF1B12900C50ADE26E6AB149C6674CC87CEB884F7BBEF6029F33ED4AA64F3FEE`
- `build/original-build/original_recovered_all.o`: `7AA2B4371DABBE514F8109F698B09C563BF3CEE081B629CCACDFC123D36C61F6`
- `build/original-build/original_build_manifest.json`: `2D7FB045353D89F45B6F7DEC9818110DFFB4EE3C7D3B136567A9F84B8AD64A08`
- `research/FULL_GAME_PROGRESS.json`: `56A2E28D4C902D9C94246E5CF3FDC025D85BAEF7B40EACBEA2DCE1FD5DEF653A`
- `research/FULL_GAME_PROGRESS.md`: `95E8FD018D368C8269E467DB5B43A19A3C0AEC27C650E10176CA8648BE6F358F`
- `research/MERGED_DECOMP_PROGRESS.json`: `671BCBBEB8DD9B076A9B1F78142C926F9F8786E19A66EBB80ED6EBA4F372FE1C`
- `research/MERGED_DECOMP_PROGRESS.md`: `B36C86716DD9D417E54F6F9F613A15FAC43E29A122CD7A0B5076FCDFDE7E2590`
- `BASELINE_MANIFEST.json` unchanged: `5764FB0D3B8000CF5251544E54F5D04BAF8DFD6786E89711D2A58DBF2E9ED154`

## Limits

- The original-source build is relocatable and **not a matching DOL**. No boot or gameplay validation was performed.
- The whole-game assignment **remains in progress**.

## Next work

- The CC10 block onward: player byte `+0x87AF == 7` countdown at `self+0x2C4` with `DUN_RandomNumber(0,100)` (`0x8004CC1C`–`0x8004CCC8`), then the `0x8C`/`0x30C`/`0x308` gates (`0x8004CCC8`–`0x8004CD38`), then the `0xB36C`/`0x87AD` gates (`0x8004CD38`–`0x8004CDE8`).
- Then the remaining `func_8004AFAC` tail from `0x8004CDE8`.
