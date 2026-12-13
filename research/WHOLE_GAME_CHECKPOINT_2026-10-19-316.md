# Whole-game checkpoint 316 — D320 special bits

Date: 2026-10-19  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Recovery increment

Recovered the `func_8004AFAC` block from `0x8004D320` through the `0x8004D378` join in `research/player_combat_zero_target_d320_special_bits.cpp`.

- The halfword at `player+0x873C` is set to 0 on every path.
- If `r29` bit `0x00080000` is set, bits `0x20`, `0x40`, and `0x80` are cleared from `r29`.

`r28` is unchanged. No calls are made on this path. The next block (`0x8004D378`) reads and clears the `r21`-based global halfword at `r21-0x78C4` (bit `0x100`) and calls `MATHS_VectorMagnitude`, so it is outside this claim.

## Verification

`tools/verify_player_combat_zero_target_d320_special_bits.py` passes **4,512 pristine-DOL comparisons**, comparing the full 0x400-byte instance, the player halfword `+0x873C`, and returned `r28`/`r29`. Cases cover the four bit combinations of bit 19 and bits 5, 6, and 7, with random higher bits, and randomized starting halfword values (0, 0xFFFF, 1, 0x8000) and memory.

Report: `build/research/player-combat-zero-target-d320-special-bits-verification.json`

## Build and inventory

- `tools/build_original.py` and `tools/build_full_game_inventory.py` include the D320 candidate.
- Original-source build succeeds.
- Kitchen render verification passes 1,536 cases.
- Inventory: 1,487 / 2,385 routines verified; 297,216 verified code bytes including SDK/runtime; 276,800 / 771,668 game-specific bytes (35.8703%); 543 assembly fallbacks (462,904 bytes); 355 SDK/runtime routines (172,972 bytes).
- 13-input reconciliation passes.

Path-level only: `func_8004AFAC` remains an assembly fallback; no routine or byte credit is added.

## Evidence hashes

- `research/player_combat_zero_target_d320_special_bits.cpp`: `FD6FFE16C55CDE00E82EEA361FA9A96F146161EC0F487FC2F2F5B5AC3B07465D`
- `tools/verify_player_combat_zero_target_d320_special_bits.py`: `67F03E00EB24DACC5F7E508E63FE9ED1CF2CD8C1D188FCD2E2FC3CE7CAA8C11B`
- `build/research/player-combat-zero-target-d320-special-bits-verification.json`: `114A4CBA17881C654DD694BFDDAABAB80A5863E4F73019E462A1052B4F4E3473`
- `tools/build_original.py`: `DA72A446A02046D5CA69B2316F404232C8B5589A6F728F7D28F03848CCB44C72`
- `tools/build_full_game_inventory.py`: `72F724BC7CFC00F54BE9DC0DE2DF122D693BB09AAA572C3B16A5AE273D36B16A`
- `build/research/kitchen-render-verification.json`: `1693D8FE2098A83D01AFF3433FCB077D64E2E8DA943D808FB49B894F684BDC8C`
- `build/original-build/original_recovered_all.o`: `B7564B1405DC9C54148B266CFC0DB8245A3F1EDF4A70A05DEA5EA4DB722F774D`
- `build/original-build/original_build_manifest.json`: `DE13EBDE520FBCCA699175C367ABEF63D9D0FE2696CEDE8C6FD0ECD5C22328F5`
- `research/FULL_GAME_PROGRESS.json`: `13EE2C4DD1A6C625A8A4ED7C044E453983A91CE568742AA3815F0108671D7EC6`
- `research/FULL_GAME_PROGRESS.md`: `5D9A024C5001ADD2AF854920936CC9007BAF559277DB30FB7FAF37BD067A501C`
- `research/MERGED_DECOMP_PROGRESS.json`: `44F6D9623EE86C710290D6C4AB04603B4696C50B354503DF318155E268182E9B`
- `research/MERGED_DECOMP_PROGRESS.md`: `2F54B5F35199F64E3DF36B794C23C79C8949E2A4558C7CD24E52EA1B55B1B3BC`
- `BASELINE_MANIFEST.json` unchanged: `5764FB0D3B8000CF5251544E54F5D04BAF8DFD6786E89711D2A58DBF2E9ED154`

## Limits

- The original-source build is relocatable and **not a matching DOL**. No boot or gameplay validation was performed.
- The whole-game assignment **remains in progress**.

## Next work

- `0x8004D378`–`0x8004D3FC`: the `r21-0x78C4` halfword clear of bit `0x100`, the `MATHS_VectorMagnitude` call at `0x8004D390` (result in `f31`), and the `r14`/`0x74(r1)` branch to `0x8004D3FC`.
- `0x8004CF60`–`0x8004CFF8`: the MATHS angle block shared with the 0x2F path.
