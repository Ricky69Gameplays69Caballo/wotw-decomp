# Whole-Game Decompilation Checkpoint 183 — 2026-10-19

## Completed

Recovered and integrated `func_80069778`, a four-byte Beach arena leaf that immediately returns. The compiled PowerPC function was linked at its original address and byte-compared to the pristine DOL; both bodies are `4e800020`. The hash-bound verifier passed. The original-source relocatable build succeeded with the candidate included, the inventory marked it `RECONSTRUCTED_VERIFIED`, and 13-input reconciliation succeeded. This is not a matching DOL.

## Whole-game inventory

- Catalogued routines: 2381
- Complete verified routines: 1399
- Verified code: 275212 bytes, including 20416 SDK/runtime bytes
- Game-specific code: 254796/771668 bytes (33.0189%)
- Assembly fallback: 627 routines / 484908 bytes
- SDK/runtime catalogued: 355 routines / 172972 bytes
- Original DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Evidence hashes

- `research/func_80069778_candidates.cpp` SHA-256: `e9fa75af19618ec70d6f0ddcfd43d39ec758b29eb4af9cb0a9810a05d3d0ae07`
- `research/func_80069778_candidate.ld` SHA-256: `f3040ed2b6218665405ec40bd5e811821d35b9713c49de6bb9d446af21588d4c`
- `tools/verify_func_80069778.py` SHA-256: `88231da6f988eea7f68e3de5c47358c126f0415cf63c6592be96122c4866ca79`
- `tools/build_original.py` SHA-256: `5c1802baaab142374f9471edf485163ac1c997cebd1d5a8785f0186da8866ca0`
- `tools/build_full_game_inventory.py` SHA-256: `2bb5d23d11f1e0f44b238869f8567d89fcb5a28e65e4d7512bbd13ca434f5143`
- `build/research/func-80069778-verification.json` SHA-256: `eb5c44b6256c73d4c3f86ef0bcd57bb69128284854d1cf2d932e902381e8a2cd`
- `build/original-build/original_recovered_all.o` SHA-256: `852d5fcf1da4e120288543359c15b7ebb17ee096dbda0050ae357d029d76f0fd`
- `build/original-build/original_build_manifest.json` SHA-256: `2df9c8302fd9f20c6bf6f60421fa813156f29e92a29947c67ca6baffbb4b3dd8`
- `research/FULL_GAME_PROGRESS.json` SHA-256: `25990bbecd9d6cad2daeebee468bc85f7984fd5802ae3b69886b4a9a3595ce00`
- `research/FULL_GAME_PROGRESS.md` SHA-256: `b79f59576664fba09d0d01e9d79e66f1347ff2216c3a695b4f49b2d27adbb689`
- `research/MERGED_DECOMP_PROGRESS.md` SHA-256: `30a003902761916df76348927ad9275e65b16895e2fac346ee0acb4cfede11d6`
- `baserom.dol` SHA-256: `93067230ad68901dd41f56752dc431d6c6904f75cd85d754eeea619f982adc14`
