# Whole-game checkpoint 296 — C418 stack gate

Date: 2026-10-19  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Recovery increment

Recovered the `func_8004AFAC` shared block from `0x8004C418` through the `0x8004C454` branch boundary. It tests `(r22 & 0xA) == 0xA`. When set, a nonzero stack word at `SP+0x80` ORs `0x00100000` into `r29`; otherwise, when `(r22 & 4) == 0`, it ORs `4` into `r29`. The path preserves `r28` and CR3.

`tools/verify_player_combat_zero_target_c418_stack_gate.py` passes **1,792 pristine-DOL comparisons**, covering all low `r22` masks, three stack values, all CR3 nibbles, and randomized fixtures. The preceding `0x8004C3E0` D7F4 caller-return span passes **3,584 cases**, comparing full AI memory and RNG state; the C378 property-roll span passes **2,720 cases**.

The new path is integrated into the original-source bundle and inventory. Original-source relocatable build succeeds with **243 modules**. Kitchen render verification passes **1,536 cases**. Inventory refresh and **13-input reconciliation** pass. These path-level results add no routine or byte credit. Inventory remains **1,487/2,385 routines**, **297,216/965,056 total code bytes**, **276,800/771,668 game-specific bytes (35.8703%)**, **543 assembly fallbacks / 462,904 bytes**, and **355 SDK/runtime routines / 172,972 bytes**. `func_8004AFAC` remains an assembly fallback overall. The build is nonmatching; no boot/gameplay validation was performed.

## Evidence and build hashes

- C418 stack-gate report: `build/research/player-combat-zero-target-c418-stack-gate-verification.json` (SHA-256 `9A36E496BCF8606F7A2CC374D4ED90D6A33155D717BC05BF675ACDF6E1A9CCC1`)
- C418 stack-gate candidate: `research/player_combat_zero_target_c418_stack_gate.cpp` (SHA-256 `7685D3C6322885193DEA83AF142B143042E7E4B99DCA37CF1DC6537D362E1BF6`)
- C418 stack-gate linker script: `research/player_combat_zero_target_c418_stack_gate.ld` (SHA-256 `D560BB356420A0B63A0AACBED56E64753C58B873AEE6A9F56A7A8A8F8FC0022D`)
- C418 stack-gate verifier: `tools/verify_player_combat_zero_target_c418_stack_gate.py` (SHA-256 `ADBF1FB52B7AC6EDDB886A66445E2B1D1DF7485BFC080A3B14A90D20AC5FAD8C`)
- D7F4 caller-return report: `build/research/player-combat-zero-target-d7f4-return-verification.json` (SHA-256 `EC2860322B797B903DDC0967B2CF99997E7E364DD23DCA383598DB270D7C5326`)
- Original build integration: `tools/build_original.py` (SHA-256 `975B3A0B055CC3EE6653AE30CB94DF00AB332E37E978DD66621726C6B0FBB572`)
- Inventory integration: `tools/build_full_game_inventory.py` (SHA-256 `266B0560CEA8226BC46472BE9B05D297D345D8C6DFD4B3A29B195000618005F1`)
- Original-source bundle: `build/original-build/original_recovered_all.o` (SHA-256 `DDAF8FA738F950E9113515B3F2D5E21E6598EB8A884AA8D58CF9728412E498CE`)
- Original-source manifest: `build/original-build/original_build_manifest.json` (SHA-256 `29127BA23659415782A902090736E37C92DBD6B37EDA26083BB1F8876D147874`)
- Kitchen render report: `build/research/kitchen-render-verification.json` (SHA-256 `30EEB23AE4FD910ED1D2AAEA48C26878966B3B7B53400B8811ECECD90C2A92F8`)
- Full-game inventory JSON: `research/FULL_GAME_PROGRESS.json` (SHA-256 `F402B3909E3967F99C9EC6682F6FA62727A4DCD82196B4F3C8BC9340A160E607`)
- Full-game inventory Markdown: `research/FULL_GAME_PROGRESS.md` (SHA-256 `800C1EC20E40E731821E484B1C45E62C319239C9827D74F7264395BF50C744F6`)
- Merged progress JSON: `research/MERGED_DECOMP_PROGRESS.json` (SHA-256 `4F07A926604E3E1C1B8666860CC992775424B005F73F6BEFDFF5CCC20EB4CFBB`)
- Merged progress Markdown: `research/MERGED_DECOMP_PROGRESS.md` (SHA-256 `5B72FD5F6FC9DB33A7F722A6A4D206F08821A8DE5762ABE821129A3D193E7BB4`)
- Baseline manifest remains at the previously recorded SHA-256 `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154`.

## Changed paths

- `research/player_combat_zero_target_c418_stack_gate.cpp` and `.ld`
- `tools/verify_player_combat_zero_target_c418_stack_gate.py`
- `tools/build_original.py`
- `tools/build_full_game_inventory.py`
- `build/research/` C418 stack-gate report, ELF, and object; refreshed Kitchen render artifacts
- `build/original-build/` refreshed original-source bundle and manifest
- `research/FULL_GAME_PROGRESS.json` and `.md`
- `research/MERGED_DECOMP_PROGRESS.json` and `.md`
- `NEXT_STEPS.txt`
- `WORKSPACE_STATUS.txt`
- `research/WHOLE_GAME_CHECKPOINT_2026-10-19-296.md`

## Next work

Continue at `0x8004C454`, recovering both sides of the CR3 split and the subsequent per-player combat/action checks. Continue across the remaining `func_8004AFAC` tail and then broaden into uncovered original-game routines.
