# Whole-Game Decompilation Checkpoint 184 — 2026-10-19

## Completed

Recovered and integrated `func_800CC820`, a complete 64-byte record initializer. It clears the known halfword and word fields, sets the record size field to `0xA4`, and initializes the internal pointer at offset `0x30` to the record's offset `0x34`. Its DOL differential verifier compared the full 0x220-byte record across 128 deterministic initial patterns and checked stack and pointer state. All cases passed. The original-source relocatable build and inventory completed; 13-input reconciliation passed. The build is not a matching DOL.

## Whole-game inventory

- Catalogued routines: 2381
- Complete verified routines: 1400
- Verified code: 275276 bytes, including 20416 SDK/runtime bytes
- Game-specific code: 254860/771668 bytes (33.0272%)
- Assembly fallback: 626 routines / 484844 bytes
- SDK/runtime catalogued: 355 routines / 172972 bytes
- Original DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Evidence hashes

- `research/func_800CC820_candidates.cpp` SHA-256: `3f6e6224506b10162a245c01971620a36396e9482218f1836809eb94dc7bea7f`
- `research/func_800CC820_candidate.ld` SHA-256: `950ca38544e25d9e2c31839a753a6d4366a2f39bdfc3f4d46be2f95556cb2369`
- `tools/verify_func_800CC820.py` SHA-256: `c58f874c2499c64ca82900a4226d85fd27e179683f76bc647a51f6a60019848d`
- `tools/build_original.py` SHA-256: `d957e0c75d6d5cf276a5f1beea537985ebabaffb11cc8834548b040d6dade9ef`
- `tools/build_full_game_inventory.py` SHA-256: `1c09d77ae35c6ec6ba4092fa8961b9a1afa00a7d20a41e5d5dfbcd0d3c260c93`
- `build/research/func-800cc820-verification.json` SHA-256: `f7348147f3cff7d7518e599cfb3d9cd3584403f057ae71e17e456782f7fb9ce9`
- `build/original-build/original_recovered_all.o` SHA-256: `7720357a327d7934e4beb2fee3678cda4a0650272dc4d0d52205ba7f4e236d7e`
- `build/original-build/original_build_manifest.json` SHA-256: `9f6c9f3f1eb21c0e48ea6425172215e0bfdca3352bbeab4cd466f8d2c7e210d2`
- `research/FULL_GAME_PROGRESS.json` SHA-256: `e8d012511c56e90837537b6db20780a4274c55fb2071bfb19b4ce14fc00cea99`
- `research/FULL_GAME_PROGRESS.md` SHA-256: `d767004be18c984765c89f80bc8d59566c87c577afae5610a9bb00e5601a168d`
- `research/MERGED_DECOMP_PROGRESS.md` SHA-256: `2c65da4f527f5a0ee310fde3f39beaf68b7a49a58b671bb1e750cea10f071b3d`
- `baserom.dol` SHA-256: `93067230ad68901dd41f56752dc431d6c6904f75cd85d754eeea619f982adc14`
