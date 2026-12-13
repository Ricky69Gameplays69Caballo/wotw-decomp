# Whole-game checkpoint 234 — renderer vector metadata

Recovered and integrated `func_800C57C0` (176 bytes), the renderer metadata setter called by event-instance initialization. It records three vector components and a tag after checking the global renderer gate, resource lookup, and registry active flag. Differential verification passed 76 cases across those gates, varied vectors, and tags; logger and lookup calls were intercepted identically.

The original-source build passed with the candidate. Inventory refresh and 13-input reconciliation passed. Build remains relocatable/nonmatching; no boot/play validation.

## Inventory

- Catalogued routines: 2,385
- Complete verified routines: 1,450 (284,484 bytes including 20,416 SDK/runtime bytes)
- Game-specific verified code: 264,068 / 771,668 bytes (34.2204%)
- Assembly fallback: 580 routines / 475,636 bytes
- DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Evidence hashes

- `research/event_renderer_metadata_candidates.cpp`: `dde2dad5b381a829355a45280a648e39e813e50180890f698f206ceea72b3db8`
- `research/event_renderer_metadata_candidates.ld`: `3b69d4b58b437b980d17350955d7749e2683571ac2d62fd93c77f4e93e2a3807`
- `tools/verify_event_renderer_metadata.py`: `c47685886ab18888a34e6e8fb0bce1ebdc81e6b9338dfb7a056c123c99553c8e`
- `tools/build_original.py`: `719b73061c756c4884d7473eeeaeb44d4d783c3757e800cbaff2e2f85b991310`
- `tools/build_full_game_inventory.py`: `a1f960ce7d979ac8862a84e4de5f9b6d1e3329073c295f8b5d98de1a6785ac3e`
- `build/research/event-renderer-metadata-verification.json`: `c09a9815d8c95a193ac322d7711ddaf1891895f4516707d40261f02c8b828a5b`
- `research/FULL_GAME_PROGRESS.json`: `eddef286c8372ede729ed6815f99b77793b1eec16984144e568b0a8f47869f82`
- `research/MERGED_DECOMP_PROGRESS.json`: `863178f6e7ad827d13c8bfbed79f41c8d72875182f7145b2ac724e887a949af5`

## Next work

Continue `func_800BD8D0` (2,464 bytes) through its remaining resource and renderer dependencies. `func_800C316C` is a large multi-format resource dispatcher; proceed by mapping its branches and validating resource-format paths. Whole-game decompilation remains unfinished.
