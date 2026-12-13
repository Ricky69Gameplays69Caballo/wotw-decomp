# Whole-game checkpoint 264 — kitchen texture reset full-function verification

Date: 2026-10-19  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Recovery and verification

Upgraded evidence for the complete 520-byte `ResetTextures__10CKitchenSEb` routine at `0x8006E650`. Its readable implementation remains integrated in `research/environment_candidates.cpp` and the original-source bundle. A dedicated verifier compiles an isolated copy for comparison and asserts that its function body is identical to the integrated definition before running.

`tools/verify_kitchen_reset_textures.py` compared it against the pristine DOL in **720 cases** across both flag modes, texture reset thresholds, animation frame boundaries, cursor batch lengths, randomized rows, call ordering, full event/row memory, callee-saved GPR/FPR state, and stack/global registers. `func_800B1B00` and `func_800B1EC4` are intercepted identically, with object/mode and traversal order checked; helper internals are outside this claim. Result: **PASS**, `build/research/kitchen-reset-textures-verification.json`.

Report SHA-256: `2EF74D6D7DD0301E0836B133A0345CB895F8B81F0105443C33670DE0CBA2E124`.  
Integrated source SHA-256: `52427EF56FA552F53FAC0E605CAAB3B94AB7D44C8A0585E1C12D017105D7978B1`.  
Isolated candidate SHA-256: `653FF25F42FF49664BC48CD562F08BCE7044646623C25760DA7A14F8CAB256DF`.  
Candidate ELF SHA-256: `8A7099C546B765229517039E8068E6800A69CA931616607038FA8009701D70EF`.

This routine had already been included in the verified inventory from two broad player-suite calls, so this stronger 720-case suite does **not** increase routine or byte totals. It replaces the inventory's evidence with the dedicated routine report. The previous kitchen path recoveries remain path-level only. The kitchen renderer suite was rerun after inventory metadata changes and passes 1,536 cases.

## Build and inventory

Original-source relocatable build succeeds with **213 modules**; object SHA-256: `797AC6CAA7777B43FD9B23A18A1F4C1E2F839B47140B51AA482B064686306DDF`; manifest SHA-256: `8D921978A869FDDC04DF4683633B56C7168800AFCD28678A04B237047BFB145D`. The refreshed inventory and 13-input reconciliation pass. Inventory remains **1,481/2,385** routines; **293,496** verified bytes including 20,416 SDK/runtime bytes; **273,080/771,668** game-specific bytes (**35.3883%**); 549 assembly fallbacks / 466,624 bytes; 355 SDK/runtime routines / 172,972 bytes.

The full DOL remains nonmatching; no boot/gameplay validation was performed. `BASELINE_MANIFEST.json` is preserved. Workspace is not a Git checkout.

## Changed paths

- `research/kitchen_reset_textures_candidate.cpp` (isolated copy, body equality checked against integrated definition)
- `research/kitchen_reset_textures_candidate.ld`
- `tools/verify_kitchen_reset_textures.py`
- `tools/build_full_game_inventory.py` (prioritize the dedicated full-function suite over the old two-call report)
- `build/research/kitchen_reset_textures_candidate.o` and `.elf`
- `build/research/kitchen-reset-textures-verification.json`
- `build/research/kitchen-render-verification.json` (refreshed)
- `research/FULL_GAME_PROGRESS.json` and `.md`
- `research/MERGED_DECOMP_PROGRESS.json` and `.md`
- `WORKSPACE_STATUS.txt`
- `NEXT_STEPS.txt`
- `research/WHOLE_GAME_CHECKPOINT_2026-10-19-264.md`

## Continuation

The whole-game objective remains unfinished. Continue the kitchen event process beyond the verified counter/effect gate, then move to additional arena and gameplay systems. Pursue full-entry process recovery, original data/layout and linker matching alongside behavioral verification; keep partial paths and full functions separately accounted.
