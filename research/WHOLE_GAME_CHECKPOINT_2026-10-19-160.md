# Whole-game decompilation checkpoint — natural-log reducer

## Recovery increment

Reconstructed complete 656-byte `func_800C7A24` and replaced the DOL call inside `func_800C78F8` with the recovered source routine. The natural-log reducer handles zero, signed inputs, subnormals, infinities, and NaNs; it performs exponent reduction and evaluates the original polynomial with matching fused operation order.

Direct natural-log verification passes 384 bit-for-bit DOL comparisons, including randomized mantissas across `[0.5, 1)` and `[1, 2)`, plus exceptional values and random bit patterns. The common-log wrapper's 128 DOL cases also pass with the candidate reducer called internally. Combined frontend verification passes 2,210 cases across twenty-three routines. Shared cleanup verifier passes 8 cases.

Original-source relocatable build, inventory, and 13-input reconciliation pass. Inventory reports 1,387/2,381 routines and 273,776/771,668 game-specific bytes (32.8328%); 639 assembly fallbacks/486,344 bytes; 355 SDK/runtime routines/172,972 bytes. The object is not a matching DOL; no boot/play validation was run.

Baseline manifest SHA-256 remains `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154`; target DOL SHA-1 is `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`.

## Evidence and changed paths

- `research/frontend_misc_candidates.cpp` — SHA-256 `6f72e0b602bde8337e8cea6c93d2e5a351c85dd821b27f945a251c456dcc045e`
- `tools/verify_frontend_misc_init.py` — SHA-256 `01bcaa0523fea91279582bbf3427acf7e1677f7ce90648819164add9102cdf2f`
- `tools/build_full_game_inventory.py` — SHA-256 `46f08e4f06f8ec1abf3f7c9d8e54e7af16d07d3ba89cd0ddf36d497c2295a4a3`
- `build/research/frontend-misc-init-verification.json` — SHA-256 `b35abb8985a1c6dd53d31b075fb5ba13fbf790d1af1619a9c64f6d93a0bac220`
- `build/research/frontend-misc-cleanup-verification.json` — SHA-256 `2c3481cb93d745e620ced30234bc8183b85c62705ee86f0086a7fc14a28a188b`
- `build/original-build/original_recovered_all.o` — SHA-256 `e2a4264242086fd4c7a2f363c6c035c68b70181fb643ddd2dc47783a1148686a`
- `build/original-build/original_build_manifest.json` — SHA-256 `b062396264de01b6c71020ca030cc05b0ff014a99d3ad796ef901054db130320`
- `research/FULL_GAME_PROGRESS.json` — SHA-256 `6f7ca2fbb88a22871de0e7558f36b7631d3c5012f2d7aea662820cfc3b7f2f72`
- `research/MERGED_DECOMP_PROGRESS.md` — SHA-256 `adc7e11e2e365d39e3c89d826d3022f1de8bed8840cdd274256f61d4e4b91b44`

## Next

1. Continue game-owned fallbacks around frontend math/resource code, then move back to `func_80031FBC` environment/collision paths.
2. Recover more complete routines across collision, player/combat, arena logic, frontend, and audio/runtime.
3. Pursue executable matching separately from source recovery.

Whole-game decompilation remains active and incomplete.
