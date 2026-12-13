# Whole-game checkpoint 310 — CE3C target-index timer

Date: 2026-10-19  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Recovery increment

Recovered the `func_8004AFAC` block from `0x8004CE3C` through the `0x8004CEBC` join in `research/player_combat_zero_target_ce3c_index_timer.cpp`.

- If `r22 & 1 == 0`: store `0xFFFF` (-1) to the signed halfword at `self+0x48`.
- Otherwise, with `v = (int16)self[0x48]`:
  - `v == -1`: `percent = 100 - (int8)self[0x2E7]`; `scaled = percent * u8FramesPerSecond` (low 32 bits); `quotient = mulhwu(scaled, 0x51EB851F) >> 3`; store `(fps & 0xFFFF) + quotient` as the halfword.
  - `v > 0`: store `v - 1`.
  - otherwise: `r29 |= 0x40000000`; no store.

`r28` is unchanged on every path. No calls are made.

## Verification

`tools/verify_player_combat_zero_target_ce3c_index_timer.py` passes **4,648 pristine-DOL comparisons**, comparing the full 0x400-byte instance and returned `r28`/`r29`. Cases cover index halfwords around -1, 0, 1, 0x7FFF, 0x8000, and 0x00FF/0x0100 boundaries; signed bytes around 100 and 0x80/0xFF; FPS values 0, 1, 30, 60, 255, 0xFFFF, 0x10000, and 0xFFFFFFFF; and randomized registers and memory. The `mulhwu` quotient is reproduced with a 64-bit product, which matches the DOL for these inputs.

Report: `build/research/player-combat-zero-target-ce3c-index-timer-verification.json`

## Build and inventory

- `tools/build_original.py` and `tools/build_full_game_inventory.py` include the CE3C candidate.
- Original-source build succeeds.
- Kitchen render verification passes 1,536 cases.
- Inventory: 1,487 / 2,385 routines verified; 297,216 verified code bytes including SDK/runtime; 276,800 / 771,668 game-specific bytes (35.8703%); 543 assembly fallbacks (462,904 bytes); 355 SDK/runtime routines (172,972 bytes).
- 13-input reconciliation passes.

Path-level only: `func_8004AFAC` remains an assembly fallback; no routine or byte credit is added.

## Evidence hashes

- `research/player_combat_zero_target_ce3c_index_timer.cpp`: `6B0644784FF966DAA37EE31157CF18731316C2D65E7F19D91D62F8ACD927D65D`
- `tools/verify_player_combat_zero_target_ce3c_index_timer.py`: `44AC67B939DFE20256D9CE2CE38B0A940E918DC5EE20929A15C57C1F958194A4`
- `build/research/player-combat-zero-target-ce3c-index-timer-verification.json`: `AFE8734B3ABCADDB3907D47F5BD8485DD23F25C456251CDA9F7D8DB3FB944133`
- `tools/build_original.py`: `3A2DA1F5791373221F3FAA53704C870B695C7E6157DE1737CC5511560539AD9E`
- `tools/build_full_game_inventory.py`: `CE4A2A01384DE117CB6AB28B5942D38D3F7C3CE0C923D8D916F3B9F4607A4FB2`
- `build/research/kitchen-render-verification.json`: `DAFB0857D5C052EF96D6BF4D88C99D523E46CB66874308F86947AD2838E1F4E7`
- `build/original-build/original_recovered_all.o`: `B210825247D43FADF8C4F4DC29CA0749804774C8BBED4015257DFF2B3BD6AA68`
- `build/original-build/original_build_manifest.json`: `A35758B0DDDB6BBC2C85472BE571F90F0633319830C9C092C95D4D58241B8EBE`
- `research/FULL_GAME_PROGRESS.json`: `DC71CD18CA33BD5E84FB2826E40CAA59C0530B13A90D7E175F62A22CCF237FE7`
- `research/FULL_GAME_PROGRESS.md`: `953127C52B4530D5602108B42E55A4913364153CC822F458CB04FCFD4E7EDDC9`
- `research/MERGED_DECOMP_PROGRESS.json`: `DADCE765033F81BEEA2E9CB1F9021656B96AD9270E7D9369822DC222BA695DC2`
- `research/MERGED_DECOMP_PROGRESS.md`: `404C762F214879320A41F61C17703F2F40D40031EA1F2AE4715293366B456F3A`
- `BASELINE_MANIFEST.json` unchanged: `5764FB0D3B8000CF5251544E54F5D04BAF8DFD6786E89711D2A58DBF2E9ED154`

## Limits

- The original-source build is relocatable and **not a matching DOL**. No boot or gameplay validation was performed.
- The whole-game assignment **remains in progress**.

## Next work

- `0x8004CEBC` onward: the player byte `+0x8740 == 0x2F` branch to `0x8004CF44`/`0x8004D000`, the `self+0x58` halfword countdown with its `DUN_RandomNumber(50, 100)` reroll (`0x8004CEDC`–`0x8004CF40`), and the `0x58` counter decrement at `0x8004CF44`.
