# Whole-game checkpoint 243 — composed event image renderer update

Recovered and integrated `func_800CCC90` (272 bytes) as readable C and composed it into the `func_800C4790` differential run. Its candidate and original DOL bodies both execute; only OS interrupt transition helpers are intercepted. The expanded 144-case suite checks complete renderer-object state memory, image and record bytes, stack-generated texture metadata, ordered calls, return handle and ABI state. Directed image formats 0, 10, 25 and `0xFFFF` exercise the format-dependent state reset/set path. The resource lookup plus renderer enable/reset/configure calls remain intercepted at identical boundaries.

`func_800C4790` (408 bytes), `func_800C4B10` (84 bytes), and `func_800C4B64` (268 bytes) remain integrated and verified. The 3,448-byte `func_800C316C` dispatcher and the remaining operations in its renderer sequence are still assembly-backed. Latest inventory: 1,463/2,385 functions verified; 288,068 total verified bytes including 20,416 SDK/runtime bytes; 267,652/771,668 game-specific code bytes (34.6849%); 567 assembly fallbacks (472,052 bytes); 355 SDK/runtime routines (172,972 bytes). Original-source relocatable build, inventory refresh and 13-input reconciliation passed. No matching DOL or boot/play validation. The whole-game objective remains active.

## Evidence hashes

- `research/func_800CCC90_candidates.cpp`: `318191e6661127e0e1792c31e36c71933a51effefa9fddcf08186e62dc963e81`
- `research/func_800C4790_candidates.cpp`: `8165fb4131bf112b130e7af5e233d4ab5551f965fe978d49b715a7da9b6e987a`
- `research/func_800C4790_candidates.ld`: `75718a34f65db7cc197cc9441d2ce3188ebe4a5aff113b590768102569037da3`
- `tools/verify_func_800C4790.py`: `0c2fd8226a70845dde19dd964ff277d28a16af3a362484eeea0a126ebc65e8f1`
- `tools/build_original.py`: `64e67833bd04521cd270ca7fc0c92a454d3fbf42f6b2523dd94ca04cc1bcaf9e`
- `tools/build_full_game_inventory.py`: `f1cb775127f45fe1ab81fd4b9d31d9e2bacb32a9dd711f89b248db5cd7a7023e`
- `build/research/func-800C4790-verification.json`: `ef9f23339af3b26d0d2ad436eb9d53fca9a1bd2f58b55f7ced5cc5d3487ad3c2`
- `build/original-build/original_recovered_all.o`: `c6097fd9b2e462039df7322d5ee6e16e38ba5fdc69ffea04ee8297db0400d552`
- `build/original-build/original_build_manifest.json`: `7a2c995e85bfc3ac98523cd79481197b4a6fa631b633ed79d99c915aa8a98922`
- `research/FULL_GAME_PROGRESS.json`: `d90d9a00aaf997e865c92e82afb0aa7c4a4848e0029cfe99446ee109ff63a4b3`
- `research/MERGED_DECOMP_PROGRESS.json`: `2c7ad628999a824a85740a46d45d546501f702aeab8100bd7e0b28fdbcab3678`
- `BASELINE_MANIFEST.json`: `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154` (unchanged)
- `baserom.dol`: GTJE5L rev 0 SHA-1 remains `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`.

## Changed files

`research/func_800CCC90_candidates.cpp`, `research/func_800C4790_candidates.cpp` and linker, `tools/verify_func_800C4790.py`, `tools/build_original.py`, `tools/build_full_game_inventory.py`, verification report, original relocatable build and manifest, refreshed progress reports, `NEXT_STEPS.txt`, `WORKSPACE_STATUS.txt`, and this checkpoint. Baseline manifest unchanged. The repository has no Git metadata, so no Git diff is available.

## Next work

Recover `func_800CCA64` and `func_800CCE48` and compose them into the renderer binding sequence. Then recover resource lookup `func_800C4D5C`, and validate a full supported resource-format path through `func_800C316C` and its `func_800BD8D0` caller. Continue all remaining whole-game source and matching-build work.
