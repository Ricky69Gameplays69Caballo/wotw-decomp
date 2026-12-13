# Whole-game checkpoint 250 — signed renderer scale lookup

The active objective remains decompiling the entire original Tom and Jerry: War of the Whiskers GameCube game. The attached goal prompt is scope/workflow guidance and remains distinct from the user's request.

Recovered `func_800D04FC` (252 bytes) as readable C. It maps positive signed inputs through three stages of the original float lookup table and maps negative inputs through floor-based hundred-unit indexing; zero returns the original SDA scale constant. The candidate reads DOL data at `0x8018F020` and `0x8025ADC8`. Differential verification passed 2,952 pristine-DOL cases: zero, positive and negative 100/1200 boundaries, dense values from -5000 through 5000, larger signed in-domain values, and 1,500 deterministic randomized inputs in [-250000, 250000]. Float return bits, stack/LR, saved GPR/FPR state, CR, and read-only source data were compared. Inputs whose lookup indices leave the valid table domain were excluded.

The C candidate is integrated into the original-source relocatable bundle. Original build succeeded; inventory refresh and 13-input reconciliation passed. Current inventory: 1,471/2,385 routines verified; 289,972 total verified bytes including SDK/runtime; 269,556/771,668 game-specific bytes (34.9316%); 559 assembly fallbacks (470,148 bytes); 355 SDK/runtime functions (172,972 bytes). The original build is nonmatching, no boot/play validation is recorded, and the large resource dispatcher and constructor remain assembly-backed. Whole-game recovery is incomplete.

## Evidence hashes

- `research/func_800D04FC_candidates.cpp`: `12592602af5200868328bf4dd6b16f57f0f6fff39492ce52e0a9fd33ee9c5719`
- `research/func_800D04FC.ld`: `bec913d5c39688c8cd27414ac0099f7f17641d17dcc5c26e66adaed8be68f099`
- `tools/verify_func_800D04FC.py`: `0023bc768fb7c3bda5f4333642b2aaf6b6359f934a7d6e37460db86907bf78aa`
- `build/research/func-800D04FC-verification.json`: `b92d34826d7c761a7cdc2c049a43260addd7dba57d9326f30f18c68ccb046fd9`
- `build/research/func_800D04FC.elf`: `6e409f96a814b697e6aa2b5fd8c064d27d94ab72520edce00f5bc2fda2f7176a`
- `tools/build_original.py`: `26ba81b0c559bc53fee90aee30ef106075a65a5c91d5a2431a55f08b34b73224`
- `tools/build_full_game_inventory.py`: `4598816804f0394c6e16ca5a09be46336c17562a3d18949432c68f109119b0bf`
- `build/original-build/original_recovered_all.o`: `88987fc8e54b953c373ce70c999bd137efb312d8e37dd2b9261a341d8400e12c`
- `build/original-build/original_build_manifest.json`: `8a514b3aa7f7345deeb2688f3b995b480baac2fc9bf7661d4a17f6ae0217beaa3`
- `research/FULL_GAME_PROGRESS.json`: `a5a99219723cc323acfd338d1d5a4881f6edaed84b3578eedea1233c0b9c4f38`
- `research/MERGED_DECOMP_PROGRESS.json`: `f5fdf841424d41ec7bf3338c40073cd55aad646494c239ff6099d3c8764069fd`
- `BASELINE_MANIFEST.json`: `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154` (unchanged)
- `baserom.dol`: GTJE5L rev 0 SHA-1 `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Next work

Continue the resource-format branches in `func_800C316C` and its caller `func_800BD8D0`, using the existing assembly-derived map at `research/func_800C316C_resource_dispatch_map.md`. The recovered `func_800D04FC` supports the constructor dependency chain, but is not a substitute for reconstructing the dispatcher or the remaining game systems and original DOL/data layout.
