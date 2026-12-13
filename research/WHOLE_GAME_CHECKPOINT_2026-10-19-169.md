# Whole-game decompilation checkpoint 169 — 2026-10-19

## Recovery increment

Added a readable state-10/11 path candidate for the 50-entry `func_80031FBC` environment loop. It decrements each state's byte counter by two with a zero floor, dispatches the verified object-deactivation helper at zero, runs state-10 horizontal damping/position updates and vertical velocity clamping, leaves surviving state-11 records stationary, and clears the shared per-entry auxiliary field. Its full-loop original-DOL differential passes 1,492 cases across every table slot, counter boundaries, randomized records, multi-object combinations, varied motion values, full memory, preserved GPR/FPR state, and stack. The deactivation helper is intercepted as an isolated dependency; its internal side effects are outside this path claim.

All 15 tracked CEnvironment path segments are current and verified. These remain partial paths and do not add complete-function or byte coverage. Original-source build succeeds; inventory/reconciliation pass across 13 inputs. Inventory remains 1,396/2,381 verified routines, 275,080/771,668 game-specific bytes (33.0018%), 630 assembly fallbacks (485,040 B), and 355 SDK/runtime routines (172,972 B).

The source output is relocatable and not a matching DOL. No boot/play validation was run. Target DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`; baseline manifest SHA-256: `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154`.

## Evidence hashes (SHA-256)

- `research/environment_state10_11_path.cpp` — `10fc6b569de56dbc3021b4604cd0023a22ead603317491dbf58b8bac295d6806`
- `research/environment_state10_11_path.ld` — `667b2c3959cd83b37150064d83fcb7effe1a9673ee35683383a28a6bfb260dd5`
- `tools/verify_environment_state10_11_motion_path.py` — `98a97c2b91cdbe703bf09b6a8472979ac7643cf71702161039d29da86c20442d`
- `tools/build_original.py` — `f27007376b5f6d8f1e562d124b27c5297f27f756ca16379421b6f0e5860baae6`
- `tools/build_full_game_inventory.py` — `0ac5c22fc26c96ff8b577046394fa317319e8e33b9e783db90ac2946f2f0fd46`
- `build/research/environment-state10-11-motion-path-verification.json` — `36d6f23432a790af654d2b253e69a582aa90341e135f69b59dbcdaf55cbbc242`
- `build/original-build/original_recovered_all.o` — `1821bb4cfc15c791952fe9b2ff46c853c2832492bbfb85e298416175ea027a0c`
- `build/original-build/original_build_manifest.json` — `771b94c99316069187949212ed6f60d88953e4852afa8e3aef4a173bf682d274`
- `research/FULL_GAME_PROGRESS.json` — `4f633b70bd2e72452ea01b2e8940c7d047681ccbe6899027fccff5d8c363a486`
- `research/MERGED_DECOMP_PROGRESS.md` — `e52296eb13f287776e264131db420dc70b0d92ddfa533c8cc7ed8b2a7cf66082`

## Changed paths relative to preserved baseline

- `research/environment_state10_11_path.cpp`, `research/environment_state10_11_path.ld`
- `tools/verify_environment_state10_11_motion_path.py`, `tools/build_original.py`, `tools/build_full_game_inventory.py`
- `build/research/environment-state10-11-motion-path-verification.json`
- `research/FULL_GAME_PROGRESS.json`, `research/FULL_GAME_PROGRESS.md`, `research/MERGED_DECOMP_PROGRESS.md`
- `build/original-build/original_recovered_all.o`, `build/original-build/original_build_manifest.json`
- `WORKSPACE_STATUS.txt`, `NEXT_STEPS.txt`, this checkpoint

## Next work

Continue the remaining object-state branches in `func_80031FBC`, including the complex state-5 explosion and state-8/13 multi-component updates, then consolidate the partial paths toward a complete parent routine without overcounting path tests. Continue other game systems and whole-binary matching as independent workstreams.

Whole-game decompilation remains active and incomplete.
