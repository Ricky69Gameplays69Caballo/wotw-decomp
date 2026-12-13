# Whole-game decompilation checkpoint — Beach state machine

## Recovery and verification

Promoted `func_80068FA8` (0x80068FA8, 880 bytes) from a partial source candidate to a verified readable C++ reconstruction. `tools/verify_beach_state.py` now passes 37 pristine-DOL differential cases covering all six event states plus the default state, transition equality and adjacent-frame boundaries, countdown/camera predicates, roster counts 2/3/6/15/255, deterministic RNG choices, audio/camera state and the complete event object. It also verifies the ordered arguments for the three shared per-frame effector calls. Character initialization/configuration and random helpers use deterministic argument-logged dependency stubs.

The three shared per-frame effectors (`func_80068674`, `func_80068A18`, `func_80068CF4`) are outside the verified function body. A diagnostic run that executed them against the minimal fixture faulted at `0x80068DCC` with `UC_ERR_READ_UNMAPPED`; that fixture lacks the broader runtime state those effectors expect. The passing verifier therefore bypasses their bodies after logging call order and arguments. This does not claim to verify those helpers.

## Build and whole-game inventory

The original-source build succeeds with 113 source modules and produces a relocatable object, not a matching DOL. Reconciliation checked 13 inputs. Inventory: 2,379 functions; 1,355 verified (268,720 total verified code bytes, including 20,416 SDK bytes); 248,304 / 771,668 game-specific code bytes verified (32.1776%); one unverified source candidate (980 bytes, `func_80069318`); 668 assembly fallbacks (490,420 bytes); 355 SDK/runtime routines (172,972 bytes).

The legacy gameplay audit completed 1,203 diagnostic comparisons across 686 functions, but explicitly awards no completion credit. The workspace `compiler` folder contains only `README.md`; `ngccc.exe`, `mwldeppc.exe`, `mwldppc.exe`, `powerpc-eabi-as.exe`, and `powerpc-eabi-gcc.exe` were not found by the current PATH probe. This does not establish that no custom installation exists elsewhere, but the exact legacy toolchain is unlocated and no matching DOL is available. No boot or gameplay validation was performed. DOL SHA-1 remains `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`. `BASELINE_MANIFEST.json` is unchanged. Whole-game C/C++ recovery and original instruction/data matching remain incomplete.

## Evidence

- `build/research/beach-state-verification.json` (37 cases)
- `research/beach_event_candidates.cpp`
- `tools/verify_beach_state.py`
- `research/FULL_GAME_PROGRESS.json` and `.md`
- `research/MERGED_DECOMP_PROGRESS.json` and `.md`
- `build/original-build/original_build_manifest.json`

## Next work

Continue beyond the Beach event into the broad remaining assignment: arena technical-data sections and collision loaders, gameplay initialization and movement/combat, battle lifecycle, frontend/progression, audio/presentation, and runtime/build data layout. Expand the remaining renderer candidate only with dependency evidence adequate for its claim. Continue tracking exact original-toolchain availability and the matching-DOL axis separately.

## Evidence hashes

- `research/beach_event_candidates.cpp`: `d5aa0d1a5a926006e4308e9375f06813f053087ec0cf0555b1e20b7165580e13`
- `tools/verify_beach_state.py`: `7d0f6a556f2fcb593a4fc2f18a14d953d21aa2f2177e753216d9e9e8f731d37a`
- `build/research/beach-state-verification.json`: `b5874bda69f360cdde9b631ada863ea567ce4f5a889365d7503876d7e80f39e4`
- `build/research/beach_event_candidates.elf`: `90112b77862c150f165ff08f92d7260bbdb0262e79cf08952d21ccce411ae0e3`
- `tools/build_full_game_inventory.py`: `082e5b5c78ade249480c11f5aedf3395d12c2d1b76b3d1d42ca5883b45ca4db1`
- `build/original-build/original_build_manifest.json`: `d334b845e2499684478ce53e0b132dfac7066e982679c034523bdaf9d406fe4e`
- `research/FULL_GAME_PROGRESS.json`: `9eb209ced8a421c875c826155e68e516da2b0f2c5267cb887ec81b4727d69d43`
- `research/MERGED_DECOMP_PROGRESS.json`: `b91be34cda695de1f09ff5eca3eaa9debcd17c2db692324627c193d3c2aefe41`
- `BASELINE_MANIFEST.json`: `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154`