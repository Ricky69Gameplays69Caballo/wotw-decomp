# Whole-game checkpoint 261 — kitchen active-player unfreeze path

Date: 2026-10-19  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Recovery

Reconstructed the active-player unfreeze path in `Process__10CKitchenSE`, from `0x8006F260` through its continuation at `0x8006F2DC`, as readable C. When the event state high word equals `0x031A`, it scans the configured player slots and calls `UnFreezePlayer__11CPlayerAnim` for each slot whose active flag is set. The path candidate is `research/kitchen_thaw_players_path.cpp` and is included in the original-source relocatable bundle.

This is a verified path segment, not recovery of the enclosing 2,404-byte `Process__10CKitchenSE` function. It receives **no function or byte coverage credit** in the whole-game inventory.

## Verification

`tools/verify_kitchen_thaw_players_path.py` compared the candidate path with the pristine DOL in **161 cases**. Cases cover event-state gates around `0x031A`, player counts 0–8, empty/full/alternating active-slot masks, and exact unfreeze argument/order. The DOL execution stops at the path continuation; enclosing-function ABI/register behavior is outside scope. `UnFreezePlayer__11CPlayerAnim` is intercepted identically. Result: **PASS**, `build/research/kitchen-thaw-players-path-verification.json`.

Report SHA-256: `BA817F14431CE5F869DC21C03A4CD03397A34A5122EA15130AC989210DCEBB43`.  
Candidate source SHA-256: `9314624AA7E9B8ECDC6AD60A9942602B903DD7AE1D55F5DA28F5D36D0E1F06B4`.  
Linker script SHA-256: `AF4F86FF8AA33C0A245DDE155484745D3F5C5463B33D8748C6205BF92DC08E83`.  
Verifier SHA-256: `E07181593CDD390ACC6B52F40CCECA043A13C06A6971BF9ED83AD7BB265AF61B`.

The prior full kitchen renderer test was rerun after the inventory tool changed; all 1,536 cases still pass. Its current report SHA-256 is `D96012C6C01FF1C64845068AC7F72D46939BEDC38F6269DD2219963B2A3CB1A5`.

## Build and inventory

The original-source relocatable build succeeded with **211 source modules**. Object: `build/original-build/original_recovered_all.o`, SHA-256 `70D6D91B3A47667463BDEC70DF02962C14FA17B3D67ACFDE91E0CCD87AC2D2ED`. The refreshed full inventory and 13-input reconciliation succeeded. Inventory remains **1,481/2,385** verified routines; **293,496** verified bytes including 20,416 SDK/runtime bytes; **273,080/771,668** game-specific bytes (**35.3883%**); **549** assembly fallbacks totaling 466,624 bytes; 355 SDK/runtime routines totaling 172,972 bytes.

The full DOL remains nonmatching. No boot or gameplay validation was performed.  
Build manifest SHA-256: `022356DC49F777D022C25AE4FDECB0864503276E608A57EE3E65216F1144850D`.  
Progress JSON SHA-256: `E7D78F128D88B62D969F73598DC226BA0128B5811482E746FFCA6F43B3DD2DF4`.

## Changed paths this checkpoint

- `research/kitchen_thaw_players_path.cpp`
- `research/kitchen_thaw_players_path.ld`
- `tools/verify_kitchen_thaw_players_path.py`
- `tools/build_original.py`
- `tools/build_full_game_inventory.py`
- `build/research/kitchen_thaw_players_path.o`
- `build/research/kitchen_thaw_players_path.elf`
- `build/research/kitchen-thaw-players-path-verification.json`
- `build/research/kitchen-render-verification.json` (refreshed for current inventory-tool hash)
- `build/original-build/kitchen_thaw_players_path.o`
- `build/original-build/original_recovered_all.o`
- `build/original-build/original_build_manifest.json`
- `research/FULL_GAME_PROGRESS.json`
- `research/FULL_GAME_PROGRESS.md`
- `research/MERGED_DECOMP_PROGRESS.json`
- `research/MERGED_DECOMP_PROGRESS.md`
- `NEXT_STEPS.txt`
- `WORKSPACE_STATUS.txt`
- `research/WHOLE_GAME_CHECKPOINT_2026-10-19-261.md`

The workspace is not a Git checkout, so this relative file list records the checkpoint delta; `BASELINE_MANIFEST.json` was preserved.

## Continuation

The whole-game objective remains unfinished. Next, extend the kitchen process recovery through its phase transitions, periodic effects, geometry updates, and audio/camera branches, then continue across other arena events and the remaining player, battle, engine, audio, SDK/runtime, and data-layout systems. Keep function-level completion separate from path-level evidence and full-binary matching.
