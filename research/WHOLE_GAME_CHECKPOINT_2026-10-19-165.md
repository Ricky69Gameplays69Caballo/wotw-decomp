# Whole-game decompilation checkpoint 165 — 2026-10-19

## Increment

Recovered and integrated `func_800C7298` (164 B), the asynchronous DVD transfer start/completion loop, and `func_800C7750` (64 B), the conditional invalid-descriptor diagnostic. The C7298 path resets its completion word, starts the SDK read with callback/priority, polls the two optional callback slots in order, and exits on completion or failed start. The C7750 condition compares the descriptor against positive `0xFFFF` and calls the diagnostic service only when enabled. Both are in `research/frontend_misc_candidates.cpp` and the original-source relocatable object.

Verification: C7298 direct cases and nested C733C cases are included in `tools/verify_frontend_misc_init.py`; that suite passes 2,658 comparisons across the frontend routines. `func_800C7750` passes 24 original-DOL differential cases including `0xFFFF` and nearby values, service argument, and stack/return state. Frontend cleanup passes 8 cases. `tools/build_original.py` succeeds; inventory has 2,381 routines, 1,394 verified (274,908/771,668 game-specific bytes, 32.9795%), 632 assembly fallbacks (485,212 B), and 355 SDK/runtime routines (172,972 B). Reconciliation checks 13 inputs.

The object is a relocatable source bundle, not a matching DOL. No boot/play validation was performed. DOL SHA-1 remains `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`; baseline manifest SHA-256 remains `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154`.

## Evidence hashes (SHA-256)

- `research/frontend_misc_candidates.cpp` — `f94c75ba6831b66f7cee4cfcfa2deb58767282357efd08ab04d769db32441f9b`
- `tools/verify_func_800C7750.py` — `fdbe8283021c22f783b1c593ab96ef8463465a8a3ac128b0846c2b265b49c30b`
- `tools/verify_frontend_misc_init.py` — `b825e403937fdf91920600bfee515f21b1c9e7ab078b0356376c66c2f6412ff1`
- `tools/build_full_game_inventory.py` — `14f3957a87aca0474112f11bf72ef97a4303734d7ad14b6aba19a77627b0200b`
- `build/research/func-800C7750-verification.json` — `cd00aadab4be20b78de6f763467a9f64d006fa5593459e0e25b7b9526be87278`
- `build/research/frontend-misc-init-verification.json` — `eb86d20ad9d789eb0790566b0d0cc634fcaa23f4f2118c60e498f878aa4fd7db`
- `build/research/frontend-misc-cleanup-verification.json` — `1fb193ed584047d8332ef44fdaa06a621b4279d3faa59910c68580f84fd02c0c`
- `build/original-build/original_recovered_all.o` — `1f219c4742a9c1ab818d6818e58bdf9bbd597377be0c7b2c8820c6bfe56e0296`
- `build/original-build/original_build_manifest.json` — `8bd0efa041fdcde4ad46b6a5947e2300a01a58d8262f9d0bd5aabe34a5fc42ba`
- `research/FULL_GAME_PROGRESS.json` — `a3ae1227b5515c93f537edcd5526cdbb8b43c99bf27f00634454fcad70c045b8`
- `research/MERGED_DECOMP_PROGRESS.md` — `53de4d5b3b9e928542509e4e20b76d6f3966ece354934c451997d4ab0b5cee1b`

## Changed paths relative to the preserved baseline

- `research/frontend_misc_candidates.cpp`
- `tools/verify_func_800C7750.py`
- `tools/build_full_game_inventory.py`
- `tools/verify_frontend_misc_init.py` (existing suite refreshed against the changed candidate source)
- `research/FULL_GAME_PROGRESS.json`, `research/FULL_GAME_PROGRESS.md`, `research/MERGED_DECOMP_PROGRESS.md`
- `build/research/func-800C7750-verification.json`, frontend verification reports, original-source object and manifest
- `WORKSPACE_STATUS.txt`, `NEXT_STEPS.txt`, this checkpoint

## Next work

Recover the neighboring frontend file/descriptor routines beginning with `func_800C77BC`, then continue into other unblocked whole-game subsystems and the remaining collision/environment paths. Preserve matching-DOL and readable-source coverage as separate objectives.

Whole-game decompilation remains active and incomplete.
