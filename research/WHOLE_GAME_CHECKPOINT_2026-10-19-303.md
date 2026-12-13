# Whole-game checkpoint 303 — C8B4 sentinel action timer

Date: 2026-10-19  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Recovery increment

Recovered the sentinel action-timer branch of `func_8004AFAC` from `0x8004C8B4` through the `0x8004CA30` join in `research/player_combat_zero_target_c8b4_sentinel_timer.cpp`.

The branch is selected when the stored timer at `self+0x3C` equals the DOL constant `-1.0` (`0x800F4AE8`). Covered paths:

- Timer not `-1.0`, equal to `0.0` (`0x800F4AD0`): sets `r29 |= 0x10` when `self+0x94 < 25.0`, otherwise `r29 |= 0x08` when `self+0x94 < 50.0`. No timer store.
- Timer not `-1.0` and not `0.0`: stores `timer - 1.0`.
- Timer `-1.0`: first `rand()` roll against signed threshold `self+0x2F0`; then player float `+0xB304` against the global float at `r21-0x4CFC`; then `self+0x94 < 50.0`; then second `rand()` modulo 200, scaled by `u8FramesPerSecond / 30.0` and `/ 40.0`, stored to `self+0x3C`.

Dependencies: `rand` (`0x800827AC`) is intercepted at the call boundary with deterministic values in both executions. Float constants are read from DOL data at their original addresses.

## Verification

`tools/verify_player_combat_zero_target_c8b4_sentinel_timer.py` passes **22,500 pristine-DOL comparisons**. The comparison covers the full 0x400-byte instance, returned `r28`/`r29`, and the number of `rand` calls. Draw-count histogram: 18,484 with zero draws, 3,525 with one, 491 with two (store branch reached). Cases include `-1.0`, `0.0`, `-0.0`, NaN, infinities, threshold neighbors (25.0, 50.0), signed threshold boundaries, FPS edge values, and randomized memory.

Report: `build/research/player-combat-zero-target-c8b4-sentinel-timer-verification.json`

## Build and inventory

- `tools/build_original.py` and `tools/build_full_game_inventory.py` now include the C8B4 candidate.
- Original-source build succeeds (`build/original-build/original_recovered_all.o`).
- Kitchen render verification passes **1,536 cases**. Its report was rerun after the rebuild; without it, `Render__10CKitchenSE` was reported unverified (see below).
- Inventory refreshed: 1,487 / 2,385 routines verified, 297,216 verified code bytes (including SDK/runtime), 276,800 / 771,668 game-specific bytes (**35.8703%**), 543 assembly fallbacks (462,904 bytes), 355 SDK/runtime routines (172,972 bytes).
- 13-input reconciliation passes.

This is a path-level segment. It adds **no routine or byte credit**. `func_8004AFAC` remains an assembly fallback.

## Evidence hashes

- C8B4 candidate `research/player_combat_zero_target_c8b4_sentinel_timer.cpp`: SHA-256 `1D6ECDCE23CA1865C2363A51829A457E23FCEBDB8282294A7CD83236F0051002`
- C8B4 linker script: SHA-256 `D560BB356420A0B63A0AACBED56E64753C58B873AEE6A9F56A7A8A8F8FC0022D`
- C8B4 verifier `tools/verify_player_combat_zero_target_c8b4_sentinel_timer.py`: SHA-256 `6B3DB74F3F67243C7648AA78F7725FCDA7DBB390B5CB01A1703B9D72C18D9E49`
- C8B4 report `build/research/player-combat-zero-target-c8b4-sentinel-timer-verification.json`: SHA-256 `D11FC0448EF67661ECA67D71533B503409CF2F843E174902E045449EE0936EB4`
- `tools/build_original.py`: SHA-256 `B7BC4D9F42C8BCF184BD92ACBCF57B556DB09306377427686059B1D08AC28F03`
- `tools/build_full_game_inventory.py`: SHA-256 `BBEE0E05C3283D78D665E8E5E62654B1BACDCE05D343133C6F61D7617E3716B4`
- Kitchen render report `build/research/kitchen-render-verification.json`: SHA-256 `27D008519D3F72C36B4C4AF9BF72170DAE05A475B0FDC09D3A5BAB7F4B29787E`
- Original-source bundle `build/original-build/original_recovered_all.o`: SHA-256 `948926CBFA6180854B0CB420A9CEAF44341730E9CB13C0BDEAF01FAAD2DCD78F`
- Original build manifest `build/original-build/original_build_manifest.json`: SHA-256 `7397718610422CBF71269951C1A96797A816320CB1C2814C795A8C0E796EC819`
- `research/FULL_GAME_PROGRESS.json`: SHA-256 `1B3EDCCB0DB459DA1EF948635090E0D0BBE3744697CE1A6EA0A28FC2526E05E4`
- `research/FULL_GAME_PROGRESS.md`: SHA-256 `7D281F2489F81054482ED4FB330BB7C836FA88AEE9C0A3062C17BF666D034DB0`
- `research/MERGED_DECOMP_PROGRESS.json`: SHA-256 `F24C901C719FB99EE7D7F13E1BA6A7423B2E9D430B19C08689E68D4EAC68749E`
- `research/MERGED_DECOMP_PROGRESS.md`: SHA-256 `C7B98C5641341B74145465E53DCD3706D8E65580B1C1E0ECEF62A1045605AABB`
- `BASELINE_MANIFEST.json` unchanged: SHA-256 `5764FB0D3B8000CF5251544E54F5D04BAF8DFD6786E89711D2A58DBF2E9ED154`

## Changed paths

- `research/player_combat_zero_target_c8b4_sentinel_timer.cpp` and `.ld` (new)
- `tools/verify_player_combat_zero_target_c8b4_sentinel_timer.py` (new)
- `tools/build_original.py` and `tools/build_full_game_inventory.py`
- `build/research/` C8B4 report; refreshed Kitchen report
- `build/original-build/` bundle and manifest
- `research/FULL_GAME_PROGRESS.json` and `.md`; `research/MERGED_DECOMP_PROGRESS.json` and `.md`
- `NEXT_STEPS.txt`, `WORKSPACE_STATUS.txt`, and this checkpoint

## Limits

- The original-source build is relocatable and **not a matching DOL**.
- No boot or gameplay validation was performed.
- The C8B4 path verifier does not cover the entry from C898 (already covered by its own verifier) or the code after the CA30 join.

## Status

The whole-game assignment **remains in progress** and is not complete. Remaining work includes the rest of `func_8004AFAC`, the arena, battle, frontend, audio, SDK/runtime and data-layout areas, plus the matching DOL track.

## Next work

Continue at the `0x8004CA30` join: `lwz r0,0x8c(r1)`, the `lbl_8017D03C` table byte check at `0x8004CA40`, and the branch to `0x8004CBA0`. Then recover the remaining `func_8004AFAC` logic from there.
