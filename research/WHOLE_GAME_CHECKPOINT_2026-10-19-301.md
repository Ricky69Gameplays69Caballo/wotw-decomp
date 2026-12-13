# Whole-game checkpoint 301 — C858 D7F4 state gate

Date: 2026-10-19  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Recovery increment

Continued `func_8004AFAC` from `0x8004C858` through the `0x8004C898` join in readable C. `research/player_combat_zero_target_c858_d7f4_gate.cpp` implements the state-2 and `player+0x87AE == 0x63` gate, stores `0xFFFF` at `self+0x18`, sets caller `r29` bit 0, and dispatches `func_8004D7F4`. The verifier intercepts D7F4 identically at the call boundary because the callee is independently verified; its internals are excluded from this path claim.

`tools/verify_player_combat_zero_target_c858_d7f4_gate.py` passes **1,100 pristine-DOL comparisons**, comparing the complete instance, `r28`/`r29`, RNG state and exact call/no-call behavior through C898. Tests cover all relevant byte states and player-state boundaries plus randomized instances.

This follows checkpoint 300, which recovered C75C's two-roll object-state selection through C858 in 550 cases. The C720 nearest-object gate passes 1,472 cases and the prior C5E0 waypoint scans pass 5,696. The new path is integrated into the original-source candidate build and full-game inventory as a verified path segment, without routine or byte credit. The relocatable build succeeds with **250 source modules**. Kitchen render verification passes **1,536 cases**; inventory refresh and **13-input reconciliation** pass. Current inventory remains **1,487/2,385 routines**, **297,216/965,056 total code bytes**, **276,800/771,668 game-specific bytes (35.8703%)**, **543 assembly fallbacks / 462,904 bytes**, and **355 SDK/runtime routines / 172,972 bytes**. `func_8004AFAC` remains an assembly fallback overall. Build is nonmatching; no boot/gameplay validation was performed.

## Evidence and build hashes

- C858 differential report: `build/research/player-combat-zero-target-c858-d7f4-gate-verification.json` (SHA-256 `D82B8C5792102A403DA411BD69014CDB1D9567ED17904554FFBBFAAD054AF3E2`)
- C858 candidate: `research/player_combat_zero_target_c858_d7f4_gate.cpp` (SHA-256 `518517E4D4FF1A8F37409C740682610F11216A9A94A84FC34CD029D0A972EE4B`)
- C858 linker script: `research/player_combat_zero_target_c858_d7f4_gate.ld` (SHA-256 `D560BB356420A0B63A0AACBED56E64753C58B873AEE6A9F56A7A8A8F8FC0022D`)
- C858 verifier: `tools/verify_player_combat_zero_target_c858_d7f4_gate.py` (SHA-256 `734EA22B66D32575EB7A4BCC9BCEEB272F6E0D2E4108A7AB4F392DE6D431E2CF`)
- Original build integration: `tools/build_original.py` (SHA-256 `0AC32E390AF632A24BF805E5F9C7940265F9EB083455B957F780699E2FB5146F`)
- Inventory integration: `tools/build_full_game_inventory.py` (SHA-256 `C02A576071D71768EF0DFC76A0D745680111546CF3EAC690CECCDE636D3B465E`)
- Original-source bundle: `build/original-build/original_recovered_all.o` (SHA-256 `57E1BF74869A1B44530B6ED985917D639AF80E623583F1E907E714EE3C309530`)
- Original-source build manifest: `build/original-build/original_build_manifest.json` (SHA-256 `00320D9C7F567B05C1DD44B2DD739FB55A130A03501B117E8555990F72AD3473`)
- Kitchen render report: `build/research/kitchen-render-verification.json` (SHA-256 `9C0E7E227B89076FA53F79DEA6ED2578753111892AE378E027B2BFAD463DCFC7`)
- Full-game inventory JSON: `research/FULL_GAME_PROGRESS.json` (SHA-256 `AA78B171AE2F8A56E48E97F4965830119DEDEB199F0D67145F1AA0277B9BDF2D`)
- Full-game inventory Markdown: `research/FULL_GAME_PROGRESS.md` (SHA-256 `D02D6D19699B9E0249E4BCDBBBCC8AB281AFE7D140506796C607EF5F6C963371`)
- Merged progress JSON: `research/MERGED_DECOMP_PROGRESS.json` (SHA-256 `D43A8FA54BBA914BB594F3F9EE6A4C829E9F3144596F1A9AD63ECA6ABB856F36`)
- Merged progress Markdown: `research/MERGED_DECOMP_PROGRESS.md` (SHA-256 `9AE34A09E6E9FB8CA0F9EED0B9F56226846045B685EE9FB4E4CEA5EC68B09411`)
- `BASELINE_MANIFEST.json` unchanged (SHA-256 `5764FB0D3B8000CF5251544E54F5D04BAF8DFD6786E89711D2A58DBF2E9ED154`)

## Changed paths

- `research/player_combat_zero_target_c858_d7f4_gate.cpp` and `.ld`
- `tools/verify_player_combat_zero_target_c858_d7f4_gate.py`
- `tools/build_original.py` and `tools/build_full_game_inventory.py`
- `build/research/` C858 report, object and ELF; refreshed Kitchen render report
- `build/original-build/` refreshed original-source bundle and manifest
- `research/FULL_GAME_PROGRESS.json` and `.md`; `research/MERGED_DECOMP_PROGRESS.json` and `.md`
- `NEXT_STEPS.txt`, `WORKSPACE_STATUS.txt`, and this checkpoint

## Next work

Continue from `0x8004C898` into the `r22 & 0x80` branch, combat-state checks, random action-timer selection, and subsequent joins of `func_8004AFAC`. Keep moving across the wider game backlog after the current caller path; the whole-game objective and both completion axes remain unfinished.
