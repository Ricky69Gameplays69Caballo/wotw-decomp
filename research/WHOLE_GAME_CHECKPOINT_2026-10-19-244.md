# Whole-game checkpoint 244 — event renderer binding chain

Recovered and integrated `func_800C4D5C` (252 bytes), `func_800CCA64` (196 bytes), and `func_800CCE48` (164 bytes) as readable C. Composed them with the existing C candidates for `func_800C4790` (408 bytes), `func_800CCC90` (272 bytes), and `func_800CCB84` (76 bytes). The 212-case pristine-DOL path verifier exercises every first-free renderer index 0–63; full-table allocator fallback success/failure; missing renderer resources; null images; format IDs 0, 10, 25 and 0xFFFF; varied image metadata; and complete renderer-object/record/image memory effects. It also directly checks all 10 CCA64 mode classes and 32 CCE48 copy fixtures. It compares ordered logging/renderer/interrupt calls, return values, saved registers, stack and CR fields.

The C4D5C full-table call to `func_800C4FBC` remains intercepted with controlled outputs; allocator behavior is separately verified, but successful eviction/release has not yet been composed into this path. CCB84, CCC90, CCA64 and CCE48 are composed as C candidates. The 3,448-byte C316C dispatcher remains assembly-backed. Latest inventory: 1,466/2,385 functions verified; 288,680 total verified bytes including 20,416 SDK/runtime bytes; 268,264/771,668 game-specific code bytes (34.7642%); 564 assembly fallbacks (471,440 bytes); 355 SDK/runtime functions (172,972 bytes). Original-source relocatable build, inventory refresh and 13-input reconciliation passed. The build is nonmatching, with no boot/play validation. Whole-game objective remains active.

## Evidence hashes

- `research/func_800CCA64_candidates.cpp`: `400bfd6210acfbef4609a203c771313ebc105aa37749f58ae6d0b05536373340`
- `research/func_800CCE48_candidates.cpp`: `bc0f88935a32602e46dbdcd9e18da560074f8b769186c65e77ab37f35e0bb077`
- `research/func_800C4D5C_candidates.cpp`: `dedb24b3edf897168a63f67cc95744c652cf51dadd0bf69525b08edfcbf03111`
- `research/func_800CCC90_candidates.cpp`: `318191e6661127e0e1792c31e36c71933a51effefa9fddcf08186e62dc963e81`
- `research/func_800C4790_candidates.cpp`: `8165fb4131bf112b130e7af5e233d4ab5551f965fe978d49b715a7da9b6e987a`
- `research/func_800C4790_candidates.ld`: `aadeaf23398b3c721aea136d9fd955937ded7a21f1d4868e6e8d7eb24c07c757`
- `tools/verify_func_800C4790.py`: `660157e224c0862aaa473867bfb8bc2fb059a8b63376f5c7c3f0ad3c14abb633`
- `tools/build_original.py`: `3ab32d9eede75bb3c99ef838241a5485ea0120770e8f05f5f831641efdba61b9`
- `tools/build_full_game_inventory.py`: `3238ce9b95c8a78ff6f4c11457df12416f3d44b02976ebf3037f2df8bae83d61`
- `build/research/func-800C4790-verification.json`: `d7f8b258c58e53435ddf2d2b09549fa461682cc8c5cc43ea2a0e3e4c1d8928b6`
- `build/original-build/original_recovered_all.o`: `15c4b4d01d5183988f5f56534ff672ffeaa4c00d7ac2acb5ad142ba5053956bf`
- `build/original-build/original_build_manifest.json`: `69e339fe73715259febc11b1059f0d30e4b55fc9067e6d16309b43be1ed78244`
- `research/FULL_GAME_PROGRESS.json`: `d3a9e9b1c444ae9f1fc5fa2e0faf7cbd839c2ffb62848b95e3a28f64fd1367db`
- `research/MERGED_DECOMP_PROGRESS.json`: `65641306b87fbb8eb525371eac550714dd541836c0a0641237b8cba5a6c56805`
- `BASELINE_MANIFEST.json`: `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154` (unchanged)
- `baserom.dol`: GTJE5L rev 0 SHA-1 `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`.

## Changed files

`research/func_800CCA64_candidates.cpp`, `research/func_800CCE48_candidates.cpp`, `research/func_800C4D5C_candidates.cpp`, C4790 candidate/linker and verifier, original build/inventory scripts, verification report, original relocatable build and manifest, refreshed inventories, `NEXT_STEPS.txt`, `WORKSPACE_STATUS.txt`, and this checkpoint. Baseline manifest unchanged. This repository has no Git metadata, so there is no Git diff.

## Next work

Compose the verified renderer slot allocator and resource-release dependencies into C4D5C's full-table fallback. Then verify a complete C316C resource format path through the BD8D0 event caller. Continue readable recovery and original DOL/data-layout work across all game systems.
