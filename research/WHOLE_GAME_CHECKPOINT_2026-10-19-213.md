# Whole-Game Decompilation Checkpoint 213 — 2026-10-19

## Completed

Recovered `PSR_ClipAndAddObjectToRenderList` as a complete readable 460-byte routine in `research/renderer_clip_add_candidates.cpp`. It performs render admission and clip checking, updates the parent fallback when needed, selects the render queue from actor/record flags, enforces queue limits, and inserts record pointers. The `func_800BC4E4` clip-check dependency was intercepted identically in original and candidate runs.

Whole-function differential verification passed 1440 pristine-DOL cases. The cross-product covered enable/child state, actor-category bits, special record flags, sort byte, capacities 0, 1, 2999, 3000 and 3001, clip-check returns and mode values. Verification compared the helper call trace, return value, all six queue counters, parent field, five queue arrays, callee-saved GPRs and stack.

The original-source relocatable build succeeded, inventory integrated the full routine, and 13-input reconciliation passed. Existing admission and classification path reports remain useful independent branch evidence but receive no additional routine or byte credit.

## Whole-game inventory

- Catalogued routines: 2384
- Complete verified routines: 1428 (278,712 bytes including 20,416 SDK/runtime bytes)
- Game-specific verified code: 258,296 / 771,668 bytes (33.4724%)
- Assembly fallback: 601 routines / 481,408 bytes
- SDK/runtime catalogued: 355 routines / 172,972 bytes
- DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`
- Baseline manifest SHA-256: `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154`
- Build remains relocatable and nonmatching; no boot/play validation.

## Evidence hashes

- `research/renderer_clip_add_candidates.cpp`: `51bd4d0d38f41fd2b874a2051f1126c755c2ebc9270191a766006f85d90169d9`
- `research/renderer_clip_add_candidates.ld`: `0edbd0fdf02d752c9c2d12531a4017a671950307bc16f7dd6fde1882d9c5b1c4`
- `tools/verify_renderer_clip_add.py`: `f3ebfa4f316a80f98975588af63f1945f4f03ea3a415a74faf731fe84cf200a8`
- `tools/build_original.py`: `0236932fa200699c9ce7e8d8714b0b6bd4690a4aa7833746a99e3ce074aba67a`
- `tools/build_full_game_inventory.py`: `f1d969485e5a78eeb5cac3fae4bd24ca00d31b9a7a3cc7b62f91e18705645874`
- `build/research/renderer-clip-add-verification.json`: `12fcd03e32ab88a4014742ce8a76bac2e6a25f3d5af555a84d84b68471f657af`
- `build/original-build/original_build_manifest.json`: `723da07626b6a8ff01320bc65a34e3ddb799ecb770c5263a4a76f4b8149b20d2`
- `research/FULL_GAME_PROGRESS.json`: `fcf74aa3bb7a2ee11d8a9ca70c45ed6d82ee9fbfe48b777a85044503e19703ef`
- `research/FULL_GAME_PROGRESS.md`: `64974ebe9bdac8533c860c182d5047b981b5b0fc942e0429bda44ecc19b7843f`
- `research/MERGED_DECOMP_PROGRESS.json`: `f86b241c660acdc3587f66a7e488de0c926921cd1bfb0dc3492eaf2b0b330548`
- `research/MERGED_DECOMP_PROGRESS.md`: `82a38d10fd7ef1eafd1322bb7b0341c1452cbbb68ecaabbd823fae45a1ee044f`
- `BASELINE_MANIFEST.json`: `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154`
- `baserom.dol`: `93067230ad68901dd41f56752dc431d6c6904f75cd85d754eeea619f982adc14`

## Next work

Continue the whole-game objective. Remaining high-impact work includes the clip-check dependency, DoesAttackConnect reactions/damage/events, collision and movement callers, other rendering/scene routines, engine, arenas, frontend, audio, SDK/runtime, data layout and original build/linking.
