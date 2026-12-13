# Whole-game checkpoint 262 — kitchen water-mesh update path

Date: 2026-10-19  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Recovery

Reconstructed the three-mesh cursor traversal and row/phase update path in `Process__10CKitchenSE`, from `0x8006EE38` through continuation `0x8006EF3C`, as readable C in `research/kitchen_water_mesh_path.cpp`. The path updates each mesh's cursor records, frame-derived row values, water offsets, and ping-pong phase. `func_800B1B00` and `func_800B1EC4` are intercepted identically in the verifier, so their internals are outside this claim.

This is verified path-level evidence only. It receives **no function or byte coverage credit**. The enclosing 2,404-byte `Process__10CKitchenSE` remains assembly-backed; prior water-animation, periodic-effect gate, and active-player unfreeze paths remain partial coverage as well.

## Verification

`tools/verify_kitchen_water_mesh_path.py` compared the candidate with pristine DOL in **576 cases** across all three meshes, cursor batches and records, frame/reverse boundaries, and randomized inputs. Result: **PASS**, `build/research/kitchen-water-mesh-path-verification.json`. The verifier seeds `r25=0x50`, a live value carried into this mid-function entry from the preceding DOL block.

Water-mesh report SHA-256: `40C6BC70A5EF13433D6DA98428B6AFE72AC04CC4E4765B3445DC5E6B19F8D477`.  
Candidate source SHA-256: `6487E8BFE5904E52AB354BD5FE053F57AA51DAD84772E2CAC8E2E0D2AD459287`.  
The kitchen renderer verifier was rerun after inventory metadata changed and still passes **1,536** cases. Report SHA-256: `0FB0EEA39EDC57D7A11A492ECD4F4B02CCF712DA0E066685559551E59322C510`.

## Build and inventory

The original-source relocatable build succeeds with **212 source modules**. Combined object SHA-256: `86A5C843C0F0CEA12100B207CCDFF381E8196EC6B99A34BD9DB49B971BBA3C62`; build manifest SHA-256: `3708BB71E14D371F82644DF6A3B66B249546600D0D7B7B68F99418EA0D218442`. The refreshed inventory remains **1,481/2,385** verified routines; **293,496** verified bytes including 20,416 SDK/runtime bytes; **273,080/771,668** game-specific bytes (**35.3883%**); **549** assembly fallbacks / 466,624 bytes; 355 SDK/runtime routines / 172,972 bytes. The unchanged function/byte totals reflect the path-only claim.

The 13-input reconciliation passed. Merged progress report SHA-256: `0C28902D6525214E502372CCB1E9C45C281E8AFD1F0A7E6EEE90F7C4ABE87D96`. The full DOL remains nonmatching. No boot or gameplay validation was performed.

## Changed paths

- `research/kitchen_water_mesh_path.cpp`
- `research/kitchen_water_mesh_path.ld`
- `tools/verify_kitchen_water_mesh_path.py`
- `tools/build_original.py`
- `tools/build_full_game_inventory.py`
- `build/research/kitchen_water_mesh_path.o`
- `build/research/kitchen_water_mesh_path.elf`
- `build/research/kitchen-water-mesh-path-verification.json`
- `build/research/kitchen-render-verification.json` (refreshed)
- `build/original-build/original_recovered_all.o`
- `build/original-build/original_build_manifest.json`
- `research/FULL_GAME_PROGRESS.json` and `.md`
- `research/MERGED_DECOMP_PROGRESS.json` and `.md`
- `NEXT_STEPS.txt`
- `WORKSPACE_STATUS.txt`
- `research/WHOLE_GAME_CHECKPOINT_2026-10-19-262.md`

`BASELINE_MANIFEST.json` is preserved. The workspace is not a Git checkout.

## Continuation

The whole-game objective remains unfinished. Next recover the rest of `Process__10CKitchenSE` around phase transitions, timer/effect logic, audio and camera branches, composing verified paths only where full-entry register/ABI state can be established. Then continue across the remaining gameplay, player, battle, engine, audio, SDK/runtime, data-layout, and linker work. Keep path evidence separate from function/byte credit and full-binary matching.
