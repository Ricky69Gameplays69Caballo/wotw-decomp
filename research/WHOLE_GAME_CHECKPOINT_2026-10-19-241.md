# Whole-game checkpoint 241 — renderer-record initialization dependency

Recovered `func_800C4B10` (84 bytes) and `func_800C4B64` (268 bytes) as enabled C in `research/func_800C4B64_candidates.cpp`. The outer initializer also runs the destruction preamble. The 102-case pristine-DOL differential suite covers null and non-null objects, unsigned numeric conversion boundaries, randomized arguments, ordered calls, all 0x100 object bytes, preserved ABI state, stack, return address, and CR fields. Six D-class helpers are intercepted at identical boundaries; their internal behavior is outside the claim. Both routines are integrated into the original-source relocatable build and inventory.

The C4B64 helpers are used by multiple branches in `func_800C316C`, strengthening the verified dependency chain without claiming the 3,448-byte dispatcher is recovered. Latest inventory: 1,461/2,385 routines verified; 287,388 total verified bytes including 20,416 SDK/runtime bytes; 266,972/771,668 game-specific code bytes (34.5967%); 569 assembly fallbacks (472,732 bytes); 355 SDK/runtime routines (172,972 bytes). Original-source build, inventory refresh and 13-input reconciliation passed. This remains a nonmatching relocatable object, with no boot/play validation. The whole-game goal remains in progress.

## Evidence hashes

- `research/func_800C4B64_candidates.cpp`: `66f5fa94b76fb58cafcdd46da41f0afb7f13c16c68f40e0e4eab6deb0671b96e`
- `research/func_800C4B64_candidates.ld`: `6764c27a50086ff1d26beee02023902c243c007be9cd67a1e283d183ffdc1ba7`
- `tools/verify_func_800C4B64.py`: `0824ba56573cfe40e965c23006caa075448dc1f154fe0e06b196161f46beb196`
- `tools/build_original.py`: `784a69d70959fe546532c2a4bd173f846d5f0eb515b311d75e304fee7ae98dbb`
- `tools/build_full_game_inventory.py`: `92eb019fa731cc4a90de2587f129dc2b8270630706b6c367f507de7f105edd5e`
- `build/research/func-800C4B64-verification.json`: `727fbbe7e24d046ce6d825e92f520348905ae1fffec03266a6a04f802495e865`
- `build/original-build/original_recovered_all.o`: `02753b15d3f64ad9ec8ddea28fc2c9117a87b45a4dde32cc1e2d02ecc373b4c8`
- `build/original-build/original_build_manifest.json`: `a02a7912fff44706950ad78bd17204156c8dcac68959402b6238a4872ff95341`
- `research/FULL_GAME_PROGRESS.json`: `6d666db39f2945439e461d14515b00d01a5579ba280025959970f72a96ca4a26`
- `research/MERGED_DECOMP_PROGRESS.json`: `adc45816c7b6fdc3ffe5323a11b0499c158bcd50b35230a71319d6acc1287e02`
- `BASELINE_MANIFEST.json`: `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154` (unchanged)
- `baserom.dol`: expected GTJE5L rev 0 SHA-1 `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`.

## Changed files

`research/func_800C4B64_candidates.cpp`, `research/func_800C4B64_candidates.ld`, `tools/verify_func_800C4B64.py`, `tools/build_original.py`, `tools/build_full_game_inventory.py`, the C4B64 verification report, original build outputs, refreshed progress reports, `NEXT_STEPS.txt`, `WORKSPACE_STATUS.txt`, and this checkpoint. Baseline manifest unchanged. Repository has no Git metadata, so no Git diff is available.

## Next work

Recover the shared `func_800C4790` event-resource handler and trace its downstream routines, then resume direct format dispatch recovery in `func_800C316C` and end-to-end event resource verification through `func_800BD8D0`. Continue broad whole-game C/C++ recovery and original DOL/data-layout work.
