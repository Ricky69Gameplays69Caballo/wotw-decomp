# Whole-game checkpoint 240 — renderer resource release and reclaim chain

Recovered and integrated `func_800C4E58` (300 bytes), which releases renderer resources recorded for a registry slot, and `func_800C5108` (196 bytes), which validates and reclaims the first renderer-table resource. Their pristine-DOL differential verifiers pass 220 and 92 cases, respectively. C4E58 coverage exercises registry and renderer handles, optional secondary associations, busy/missing-record paths, and renderer-state release gates. C5108 coverage exercises unsigned priority boundaries, both table-state gates, every renderer handle, helper call order, state memory, and preserved ABI state. C5108's C4E58 and C4CF0 helpers were intercepted at call boundaries; C6C00 executed from the DOL. C4E58's verified C dependencies were composed in its own verifier.

The prior checkpoint's `func_800C4FBC` allocator remains verified in 133 cases; its C4E58/C4CF0/C6C00 dependencies each have separate C verification. The C52F8 selector remains verified in 2,883 pristine-DOL cases. Both newly recovered sources are integrated into the original-source build and inventory. The original-source relocatable build passed; inventory refresh and 13-input reconciliation passed. Inventory: 1,459/2,385 functions verified; 287,036 total verified bytes including 20,416 SDK/runtime bytes; 266,620/771,668 game-specific code bytes (34.5511%); 571 assembly fallbacks (473,084 bytes); 355 SDK/runtime routines (172,972 bytes). This remains a nonmatching relocatable object, with no boot/play validation. DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`. The whole-game objective remains in progress.

## Evidence hashes

- `research/func_800C4E58_candidates.cpp`: `a18988bda57c31715e08c77a044019d24351b497f845f5974cbb4cbfc7325b72`
- `research/func_800C4E58_candidates.ld`: `b6c22b705a2170c9a735b8dd5e0ae5d3f6fdbf804a1fb1bb065498bc9cf682fa`
- `tools/verify_func_800C4E58.py`: `8ed808368152ff9ac53c0ab088f71786d01a4add0dd2244255854f4671718628`
- `research/func_800C5108_candidates.cpp`: `700350386a4699d31ec6a5ca699bb5baff50d8bae77577dd2ba7cbcf3e43f1d9`
- `research/func_800C5108_candidates.ld`: `945fc52b3fc55fa9d4f19477c05788807ee2d4fea2eef5d3f4a43310bb42e5ed`
- `tools/verify_func_800C5108.py`: `507c6bbbdfef5db1e1a17bdbe62a7e7613699f96b74dba1ccde83e92dd4559f2`
- `tools/build_original.py`: `bde7073d00f4d843376160ebdffaf627741a9ca3cbae6beeff68faa8f4e89a3b`
- `tools/build_full_game_inventory.py`: `9651d10d71d17a3613474ccc3df952fb172069b6eb25f3e4878ca8aa4068cfb0`
- `build/research/func-800C4E58-verification.json`: `b3089336723607d54811cedef2fb2f371bc5fba9029440c44c72b610cb419efe`
- `build/research/func-800C5108-verification.json`: `c7cb1a5b4bff2bd05a918ef2280a3ba89b4008958bd5abb062ebbdc96b97e523`
- `build/original-build/original_recovered_all.o`: `dbdfe5cfe579ae141d38596529b680a7b07150842cd5de7924bb8129db235d70`
- `build/original-build/original_build_manifest.json`: `9b823330ca423a20b61f5cf057f03e967e7c9ccbe762e91f0a72c8ae8821addf`
- `research/FULL_GAME_PROGRESS.json`: `bf17896bba9f314cfdd9e330946da1fa809565799b051f5bfe8ec1ece68e0b30`
- `research/MERGED_DECOMP_PROGRESS.json`: `1adf6524ff32177dfced008bf5b92a36ece58d2bd42a6fe5526c6da883253b1b`
- `BASELINE_MANIFEST.json`: `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154` (unchanged)
- `baserom.dol` SHA-256: `93067230ad68901dd41f56752dc431d6c6904f75cd85d754eeea619f982adc14`; SHA-1 matches expected GTJE5L revision 0.

## Checkpoint file list

Changed or created: both C4E58 and C5108 candidate/linker/verifier sets; `tools/build_original.py`; `tools/build_full_game_inventory.py`; corresponding verification reports; original build object/manifest; refreshed full-game and merged progress reports; `NEXT_STEPS.txt`; `WORKSPACE_STATUS.txt`; and this checkpoint. `BASELINE_MANIFEST.json` was preserved unchanged. This repository has no Git metadata, so a Git diff is unavailable.

## Next work

Continue resource-format dispatch recovery in `func_800C316C`, using its verified class selectors and allocator/release chain. Trace and verify a complete event-resource path through `func_800BD8D0`, then continue whole-game readable recovery and original DOL/data layout reconstruction.
