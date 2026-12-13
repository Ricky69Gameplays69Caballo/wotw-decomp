# Whole-game decompilation checkpoint — expanded HUD marker renderer

## Recovered and verified

Expanded the DOL differential verifier for `func_80060C4C` (0x80060C4C, 1,688 bytes), the C++ HUD marker/alarm/progress renderer in `research/player_candidates.cpp`. It now exercises all 256 byte-sized animation modes, four player indices, varied player slots/character and texture variants, HUD layout rows, marker counts, and alarm active/progress boundaries. Across 296 fixtures, the candidate matched the original's captured render/shader/alarm calls and arguments, stack pointer restoration, and preserved GPR state. Renderer and shader APIs are matched capture sinks, so the report does not claim GX hardware behavior.

The earlier helper recoveries remain in inventory: `func_80082518` passed 24 float-bit cases, and `musunk_FUN_8007c2f0` passed 3 release cases (with 4 retain-helper cases).

## Build and progress

The 113-module original-source relocatable-object build succeeded. Reconciliation checked 13 inputs. Inventory: 2,379 routines; 1,354 verified (267,840 bytes total code, including 20,416 SDK bytes); 247,424 / 771,668 game-specific bytes verified (32.0635%); 2 unverified candidates (1,860 bytes); 668 assembly fallbacks (490,420 bytes); 355 SDK/runtime routines (172,972 bytes).

The output remains a relocatable object, not a matching DOL. No boot or gameplay validation was run. Original DOL SHA-1 remains `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`. `BASELINE_MANIFEST.json` remains unchanged. Whole-game recovery and instruction/data matching remain incomplete.

## Evidence

- `build/research/func-80060C4C-verification.json` (296 cases)
- `research/FULL_GAME_PROGRESS.json` and `.md`
- `build/original-build/original_build_manifest.json`
- `research/MERGED_DECOMP_PROGRESS.json` and `.md`

## Next work

Continue remaining arena TEC sections and collision loaders, then broader gameplay initialization, movement/combat, battle lifecycle and frontend progression. Expand full-function evidence for the incomplete Beach event state and renderer candidates. Continue across the complete executable rather than treating this HUD routine as subsystem completion.

## Hashes

- `research/player_candidates.cpp`: `e73add6747e1386231a12918acf7881f3b9771f1d7bf7b7be41fd72b339b584f`
- `tools/verify_func_80060C4C.py`: `920f16160e86afc94f1582ea03713a7bda538cb733201aa291e9f24ee53b84bc`
- `build/research/func-80060C4C-verification.json`: `4e0e0e27632ab42c7c2252b056a260f42e101bace71a44dd6d6832e0fc7060d4`
- `build/research/player_candidates.elf`: `dc35f53a068d5155bbd229947705d5afe845dd97e3628f87d344151b951c5ee4`
- `tools/build_original.py`: `13c4b2dc5342a9cafb829eb006b873d5898c871bd6a12f7fe3d61e8057cc6a29`
- `build/original-build/original_build_manifest.json`: `d334b845e2499684478ce53e0b132dfac7066e982679c034523bdaf9d406fe4e`
- `research/FULL_GAME_PROGRESS.json`: `c3d0a18704f128831d9ff168f531bdcf5dae43deccbd3b25015132fda0902a17`
- `research/MERGED_DECOMP_PROGRESS.json`: `4123e316c540d73c877936c3a5ed42e942b7864264e1092af8097cc0621751b6`
- `BASELINE_MANIFEST.json`: `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154`