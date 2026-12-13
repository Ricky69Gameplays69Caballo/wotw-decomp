# Whole-game checkpoint 242 — event texture metadata binding

Recovered and integrated `func_800C4790` (408 bytes) as C. Its 144-case pristine-DOL differential suite covers null image pointers, lookup failures, handles 0–64, unsigned dimension/offset boundaries and randomized image metadata. The comparison includes return handle, ordered dependency arguments, the complete stack-built 56-byte and 40-byte renderer parameter blocks, renderer-record/image memory and ABI state. Resource lookup and four downstream renderer operations were intercepted at matching boundaries; those helper implementations are not part of this claim.

`func_800C4790` is called by three paths in the 3,448-byte `func_800C316C` dispatcher. Its verified parameter construction provides a higher-resolution step toward composing a complete format path. Checkpoint 241's C4B10/C4B64 renderer-record initializer remains independently verified. Latest inventory: 1,462/2,385 functions verified; 287,796 total verified bytes including 20,416 SDK/runtime bytes; 267,380/771,668 game-specific code bytes (34.6496%); 568 assembly fallbacks (472,324 bytes); 355 SDK/runtime routines (172,972 bytes). Original-source relocatable build, inventory refresh and 13-input reconciliation passed. No matching DOL or boot/play validation. Whole-game objective remains in progress.

## Evidence hashes

- `research/func_800C4790_candidates.cpp`: `8165fb4131bf112b130e7af5e233d4ab5551f965fe978d49b715a7da9b6e987a`
- `research/func_800C4790_candidates.ld`: `21283e5dc2978585229a3b60287ab635c6171d57da12dbaf75e7f8abc64c64eb`
- `tools/verify_func_800C4790.py`: `0a914d33caba123cb4cf1cbdac6d7f52db68ff553dde2357c912b5e594748f5a`
- `tools/build_original.py`: `1ecf5734f306ff20f8c11ea079fb9ecf41bc6094c1d4e3acc75e727c65898604`
- `tools/build_full_game_inventory.py`: `027aab566db38fb5647e4b35be4ba25ae11012bffb487c3304740a96e6d1cf04`
- `build/research/func-800C4790-verification.json`: `961969437b961e38725428ec62ad1e23dde368734bf8d68b589eee1c0c3db466`
- `build/original-build/original_recovered_all.o`: `10c0c8b758496bfba2867a2ce649bbc9025c2471b4ab75a8fcb6d20127c67552`
- `build/original-build/original_build_manifest.json`: `d82be7dcab823a6e3a4bbe37e8de8ce0649dcbfcb69244dfa7d8847b54bae53f`
- `research/FULL_GAME_PROGRESS.json`: `55a98ae27d17bd16c076d473984d079cd6611a63fd04892fda4d9dd56c5ac524`
- `research/MERGED_DECOMP_PROGRESS.json`: `396df75594409647dae0c954c861aea1eabf7e4662f5622692e644c85e2b3244`
- `BASELINE_MANIFEST.json`: `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154` (unchanged)
- `baserom.dol` SHA-1 remains the expected GTJE5L revision 0 `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`.

## Changed files

`research/func_800C4790_candidates.cpp`, `research/func_800C4790_candidates.ld`, `tools/verify_func_800C4790.py`, `tools/build_original.py`, `tools/build_full_game_inventory.py`, its verifier report, original relocatable build/manifest, refreshed inventories, `NEXT_STEPS.txt`, `WORKSPACE_STATUS.txt`, and this checkpoint. Baseline manifest unchanged. No Git metadata is present in this repository.

## Next work

Recover the four downstream renderer operations shared with event image setup, replacing the intercepted boundaries in the path verifier. Then use their composed behavior to verify a supported format path through `func_800C316C` and the event-instance caller `func_800BD8D0`. Continue whole-game C/C++ and original build/layout recovery.
