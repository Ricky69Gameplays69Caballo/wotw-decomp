# Whole-game decompilation checkpoint — Beach renderer control flow

## Recovery and verification

Expanded verification of readable C++ `func_80069318` at 0x80069318 (980 bytes). `tools/verify_beach_renderer.py` passed 904 pristine-DOL comparisons. The fixtures exhaust every byte value for event state and for each player's status, cover all 16 representative status-class pairs in the branch-bearing states, and exercise the state-0 frame-zero token-installation call. Each case compares the event object, game fixture, render geometry, matrix table, dependency order/arguments and restored stack.

Render-list, camera/event, token, matrix, character-animation, joint, transform, lighting and skinned-submit services are logged capture dependencies and bypassed identically. This verifies the C routine's control flow, mutations, and call arguments; it does not verify GX rendering or the backend implementations. The verified source candidate is included in the original-source bundle.

## Build and whole-game inventory

The original-source build succeeded with 113 modules and outputs a relocatable object, not a matching DOL. The legacy audit completed 1,203 diagnostic comparisons across 686 functions and explicitly awards no completion credit. Reconciliation checked 13 inputs. Inventory: 2,379 routines; 1,356 verified (269,700 total code bytes, including 20,416 SDK bytes); 249,284 / 771,668 game-specific bytes verified (32.3046%); zero unverified source candidates; 668 assembly fallbacks (490,420 bytes); 355 SDK/runtime routines (172,972 bytes).

No boot or gameplay validation was performed. The DOL SHA-1 remains `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`. `BASELINE_MANIFEST.json` remains unchanged. Whole-game source recovery and instruction/data matching remain incomplete. The exact legacy compiler/linker binaries remain unlocated: the workspace `compiler` folder only contains `README.md`, and the configured PATH probe did not find ProDG, Metrowerks, or devkitPPC executables; custom installations elsewhere have not been exhaustively searched.

## Evidence

- `build/research/beach-renderer-verification.json` (904 cases)
- `research/beach_event_candidates.cpp`
- `tools/verify_beach_renderer.py`
- `research/FULL_GAME_PROGRESS.json` and `.md`
- `research/MERGED_DECOMP_PROGRESS.json` and `.md`
- `build/original-build/original_build_manifest.json`

## Next work

Move the next recovery increment into remaining world-object and engine paths. Continue arena TEC parsing beyond the collision prefix, then map and recover the remaining CEnvironment object/event paths: `func_80031FBC` (5,548 bytes) and `RenderObjects__12CEnvironment` (2,880 bytes). Follow their caller and resource dependencies, then expand into main-loop, combat, battle lifecycle, frontend, audio/runtime, and executable data layout. Preserve separate evidence for readable C/C++ behavior and matching-DOL work.

## Evidence hashes

- `research/beach_event_candidates.cpp`: `d5aa0d1a5a926006e4308e9375f06813f053087ec0cf0555b1e20b7165580e13`
- `tools/verify_beach_renderer.py`: `e082794b7cff3c40a901759cfec018125e83c70a5d846a5447faa61d001234a5`
- `build/research/beach-renderer-verification.json`: `fbe23215e1dd54be3cf293c0493d713b4b5ea5789595fe4dc45b3520f561094b`
- `build/research/beach_event_candidates.elf`: `90112b77862c150f165ff08f92d7260bbdb0262e79cf08952d21ccce411ae0e3`
- `tools/build_full_game_inventory.py`: `7112821e477690eda64159c323e87a8c539091c633b4172dd5676bba8f57bcb1`
- `tools/build_original.py`: `13c4b2dc5342a9cafb829eb006b873d5898c871bd6a12f7fe3d61e8057cc6a29`
- `build/original-build/original_build_manifest.json`: `d334b845e2499684478ce53e0b132dfac7066e982679c034523bdaf9d406fe4e`
- `research/FULL_GAME_PROGRESS.json`: `8aace5912403802f47cfd21b88eaef8bf6780521ab6a87742f5a96961cbf329a`
- `research/MERGED_DECOMP_PROGRESS.json`: `dee32cad908c1505daf9784415bcc1376ebf135440603d812e5e44cddd0ac9b1`
- `build/research/merged-gameplay-audit.json`: `ec32a5ada328ed06502a7b7af0fa524a03a3a6ea29fafe41c65597720a567aa8`
- `BASELINE_MANIFEST.json`: `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154`