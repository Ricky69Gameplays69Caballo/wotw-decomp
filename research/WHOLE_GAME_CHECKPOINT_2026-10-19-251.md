# Whole-game checkpoint 251 — signed animation-channel stepper

The active objective remains decompiling the entire original Tom and Jerry: War of the Whiskers GameCube game. The attached goal prompt is scope/workflow guidance and remains distinct from the user's request.

Recovered `func_800D05F8` (92 bytes) as readable C. It advances a signed integer animation channel with wrapping 32-bit addition, clamps to the bound for a positive step that passes the upper limit, and clamps to the bound for a negative step that falls below the lower limit. A zero step does not clamp; the first differential run exposed that detail, which was corrected from the assembly's preserved condition state. Verification then passed all 1,281 pristine-DOL cases: step/bound/value sign combinations, equality and adjacency boundaries, signed wraparound fixtures, and 1,000 deterministic randomized signed 32-bit tuples. The full 0x20-byte record, stack/SDA/LR, saved GPR/FPR state, and preserved CR were compared.

The candidate is integrated into the original-source relocatable bundle. Original build succeeded; full inventory refresh and 13-input reconciliation passed. Current inventory: 1,472/2,385 routines verified; 290,064 total verified bytes including SDK/runtime; 269,648/771,668 game-specific code bytes (34.9435%); 558 assembly fallbacks (470,056 bytes); 355 SDK/runtime functions (172,972 bytes). The original build remains nonmatching and no boot/play validation is recorded. The whole-game objective is incomplete.

## Evidence hashes

- `research/func_800D05F8_candidates.cpp`: `80d3b35c15953fbccf9a8250a3480fb9ca959be501cb8236cf41337df61e73ec`
- `research/func_800D05F8.ld`: `4e309051c816b2165053bc935f202a5f07c403978df2a6e4a5b4c4534235dd28`
- `tools/verify_func_800D05F8.py`: `cd3cdc5db9f1d048cb11dc9a3664415719edc811d4d8e8f1a9b27de6532991eb`
- `build/research/func-800D05F8-verification.json`: `83154ec5f21ecfa7441f50bbdc69ea1ff8fa31ad20fb88e40d0d9ee98080bfa9`
- `build/research/func_800D05F8.elf`: `e282612dd6e845bfd6c694209b4f46bb6a19bd5ef7098f580ad7aa1fd707ebae`
- `tools/build_original.py`: `17548bc4fbfa63ff12046df160cb519c9f4d72e1e32d796f8fccb61ac48f1e7b`
- `tools/build_full_game_inventory.py`: `7c9c1f3fb9c773c54616d5f4cc1ab9cbc8b5757e1b871e545f681ce91d281896`
- `build/original-build/original_recovered_all.o`: `b58a58d6312e7aecf3d7129988fb494233c325d636a0d1c3dbaeb9fee39c8d5c`
- `build/original-build/original_build_manifest.json`: `eed101e41f50926b0f014659d2b29cd54969f62583a9bd5248756d52501c386d`
- `research/FULL_GAME_PROGRESS.json`: `85723825e47f8e3f0cd19ae149eca55214aed4465c0859f0166f60845e8f91e7`
- `research/MERGED_DECOMP_PROGRESS.json`: `8715b91964400eb6234132e1f394865a846aa942ea29f9353701273d92a5ead5`
- `BASELINE_MANIFEST.json`: `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154` (unchanged)
- `baserom.dol`: GTJE5L rev 0 SHA-1 `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Next work

Continue recovering renderer-constructor dependencies and the resource-format branches in `func_800C316C`, then continue through the remaining game systems and original DOL/data layout. The 3,448-byte dispatcher remains assembly-backed; see `research/func_800C316C_resource_dispatch_map.md`.
