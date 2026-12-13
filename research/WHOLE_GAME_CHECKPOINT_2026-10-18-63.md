# Whole-game decompilation checkpoint — 2026-10-18 arena TEC parser

## Recovered implementation

Added readable `func_8000FC94` (`0x8000FC94`, 476 bytes) in `research/technical_data_parser_candidates.cpp`. It decodes the static collision count, converts static triangle records in place, decodes each grouped list's vectors and count, publishes counts and pointers into the game-global collision tables, converts grouped triangle records, and returns the end of the parsed prefix. `func_800C7214` and `func_800099D8` remain explicit dependencies and execute from the original DOL during verification.

`tools/verify_technical_data_parser.py` compared the independently compiled C candidate to the original DOL over 21 cases: all 13 arena `.TEC` assets in the read-only primary repository plus eight deterministic synthetic layouts, including zero-count cases. The run checked 3,814 collision records, returned boundaries, complete input buffers, the full published game-global region, list counts/pointers, vectors, and guard regions. Asset files remained read-only and were hash-bound in the report.

## Build and whole-game inventory

Added the parser candidate to `tools/build_original.py` and inventory discovery. The original-source bundle rebuilt successfully with 113 modules; the parser candidate is confirmed compiled into the relocatable object. Reconciliation checked 13 inputs, and the gameplay audit has no stale inputs.

Inventory: 2,379 routines; 1,351 verified routines, including 20,416 verified SDK bytes; 245,648/771,668 game-specific bytes verified (31.8334%); 5 unverified candidates (3,636 bytes); 668 assembly fallbacks (490,420 bytes); 355 SDK/runtime routines (172,972 bytes). Verified total-code coverage including SDK is 27.57%.

The build is still a relocatable object bundle, not a matching DOL. No boot/play validation was performed. Full-game recovery and original instruction/data matching remain incomplete. DOL SHA-1 remains `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`.

## Refreshed evidence

- `build/research/technical-data-parser-verification.json`: passed, 21 cases / 3,814 records.
- `build/original-build/original_build_manifest.json`: successful, 113 modules.
- `research/FULL_GAME_PROGRESS.json` and `.md`; `research/MERGED_DECOMP_PROGRESS.json` and `.md`.
- `tools/reconcile_decomp_progress.py`: 13 inputs checked; no stale gameplay audit inputs.

## Next work

Continue beyond collision-prefix parsing into the remaining arena technical-data sections and their collision loaders/callers. Keep pursuing the game-loop, movement/combat, frontend, arena-event, and audio backlogs; do not treat this parser milestone as completion of any entire subsystem. Continue renderer dependency `func_800B8524`, type-6/navigation cases in `func_8004AE64`, and `func_8004AFAC` beyond `0x8004B59C` as separate tracked work.

## Evidence hashes

- `research/technical_data_parser_candidates.cpp`: `f71d8b6f1b3cd45b655ad0f7cf4a1e0e99b869f6bf65f4ff1589407beffe2085`
- `tools/verify_technical_data_parser.py`: `b2b9e71b72eb2f2ca74f99074f947085416db3fa1dd3ab9fec7f7ed081619e24`
- `tools/build_original.py`: `13c4b2dc5342a9cafb829eb006b873d5898c871bd6a12f7fe3d61e8057cc6a29`
- `tools/build_full_game_inventory.py`: `90092c004493a8a42215f08f1b9b33be134137b2ca0fc7075e38888ebbf8cfdf`
- `research/FULL_GAME_PROGRESS.json`: `efd2e0ff5f29be8c8db473eba38c4fe624415b6a1b9f25185f8d10d3b7a20c3a`
- `build/research/technical-data-parser-verification.json`: `95691c904d3e3ef55d55c25b39d44de8e0689150634270a5e515d7fd323f44c1`
- `build/original-build/original_build_manifest.json`: `d334b845e2499684478ce53e0b132dfac7066e982679c034523bdaf9d406fe4e`

`BASELINE_MANIFEST.json` was preserved. Changed source/tool files for this increment: `research/technical_data_parser_candidates.cpp`, `tools/verify_technical_data_parser.py`, `tools/build_original.py`, and `tools/build_full_game_inventory.py`. The original TEC assets were only read from the primary repository; no copies were added.
