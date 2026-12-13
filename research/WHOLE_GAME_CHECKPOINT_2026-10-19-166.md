# Whole-game decompilation checkpoint 166 — 2026-10-19

## Recovery increment

Recovered and integrated four complete frontend file/descriptor routines in `research/frontend_misc_candidates.cpp`: `func_800C7298` (164 B), `func_800C7750` (64 B), `func_800C77BC` (92 B), and `func_800C7818` (80 B). The descriptor sentinel is positive `0xFFFF`; the cleanup wrapper clears global state before an optional service call, and the mode router rejects zero, forwards modes 1/2, or invokes the mode helper. Source-backed callers now use the recovered transfer and descriptor paths where wired.

Evidence: direct differential verifiers pass C7750 (24 cases), C77BC (12), and C7818 (24); the combined frontend verifier passes 2,658 cases and cleanup passes 8. The original-source relocatable build succeeds; whole-game inventory/reconciliation pass across 13 inputs. Inventory contains 2,381 routines, 1,396 verified (275,080/771,668 game-specific bytes, 33.0018%), 630 assembly fallbacks (485,040 B), and 355 SDK/runtime routines (172,972 B).

The source object is not a matching DOL; boot/play validation was not run. DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`. Baseline manifest SHA-256 remains `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154`.

## Evidence hashes (SHA-256)

- `research/frontend_misc_candidates.cpp` — `683a10e9c302bf83a319d540ebef09b3715017df5c231315833a3141fef9b65e`
- `tools/verify_func_800C7750.py` — `fdbe8283021c22f783b1c593ab96ef8463465a8a3ac128b0846c2b265b49c30b`
- `tools/verify_func_800C77BC.py` — `8ec25c61af3c1154f915690c07c36e36ef361c3a74e0702f8277cf1524733505`
- `tools/verify_func_800C7818.py` — `74db971ce8e6dce82fe3def00d2e20ef8c7ad877ecb2ecc737a41cd7266118f7`
- `tools/verify_frontend_misc_init.py` — `b825e403937fdf91920600bfee515f21b1c9e7ab078b0356376c66c2f6412ff1`
- `tools/build_full_game_inventory.py` — `b9c09b5d83b492af236d342d2cc3bba20ccfe83bcabba34a87243426ecef7c1b`
- `build/research/func-800C7750-verification.json` — `66df018b447cc0610cc70a33703f8349f374e7a48b4b5c1d7b13d5497bc01d89`
- `build/research/func-800C77BC-verification.json` — `3ef2c5ef2e5b2e3f27d791e02cb7a844f897a9f22eced15a41b7c8f9762a3332`
- `build/research/func-800C7818-verification.json` — `52136d804303e7e84a8033686ea2298accaa72174f924255243f3968da208235`
- `build/research/frontend-misc-init-verification.json` — `4beaa15b4683e8ee3ed957d60cc3211d4604b56e9c28f0fd934a3db14f4e0acd`
- `build/research/frontend-misc-cleanup-verification.json` — `fd464cf0c48d1a43573bfe0beb1a039141869f72eb5eeb1454e63a964f65685c`
- `build/original-build/original_recovered_all.o` — `1c49c62e58be53ac5848d94e7353540fe6586ba5ab5fe86c7f987afac134accc`
- `build/original-build/original_build_manifest.json` — `9857a036e666dba3bc8906f22271482f8571e60ba81cd89f2a0318261123733c`
- `research/FULL_GAME_PROGRESS.json` — `cb0953b1c8782863bf0888a808d6d5002adb632f47b7cb62bedb7266f52d4868`
- `research/MERGED_DECOMP_PROGRESS.md` — `ec5df639f8ba603c56367ce5e0acfdafe0c8949a7020ab17cf961f9b16b78662`

## Changed paths relative to preserved baseline

- `research/frontend_misc_candidates.cpp`
- `tools/verify_func_800C7750.py`, `tools/verify_func_800C77BC.py`, `tools/verify_func_800C7818.py`
- `tools/build_full_game_inventory.py`
- `research/FULL_GAME_PROGRESS.json`, `research/FULL_GAME_PROGRESS.md`, `research/MERGED_DECOMP_PROGRESS.md`
- `build/research/func-800C7750-verification.json`, `build/research/func-800C77BC-verification.json`, `build/research/func-800C7818-verification.json`, frontend verification reports, original-source object and manifest
- `WORKSPACE_STATUS.txt`, `NEXT_STEPS.txt`, this checkpoint

## Next work

Continue adjacent frontend file/resource routines, then rotate into other game-owned engine, player/combat, battle, arena, audio, and collision/environment paths. Maintain both whole-binary matching and readable C/C++ recovery as separate incomplete goals.

Whole-game decompilation remains active and incomplete.
