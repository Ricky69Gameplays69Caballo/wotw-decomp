# Whole-game checkpoint 249 — renderer registration with constructor execution

The active objective is continuing decompilation of the entire original Tom and Jerry: War of the Whiskers GameCube game. The attached goal prompt is scope/workflow input and remains distinct from the user's request.

Revalidated `func_800C4414` (92 bytes), which registers a renderer record in the global display list. The expanded 47-case differential executes the pristine-DOL `func_800CFDF8` constructor in both runs; it intercepts only the constructor's renderer-service/scale helpers and OS interrupt boundaries. It compares constructor call arguments and order, the full renderer record and embedded object state, display-list bytes, list count and global-list links, plus stack, LR, SDA registers, callee-saved GPR/FPR state and CR. Fixtures cover null records, list indices 0–64, and varied state values. All 47 cases pass. This strengthens evidence for the C registration helper; the downstream constructor itself remains assembly-backed.

The candidate remains in the original-source relocatable bundle. Build status is still successful and nonmatching. Inventory refresh and 13-input reconciliation pass. Current inventory: 1,470/2,385 routines verified; 289,720 verified bytes including SDK/runtime; 269,304/771,668 game-specific code bytes (34.8989%); 560 assembly fallbacks (470,400 bytes); 355 SDK/runtime functions (172,972 bytes). No original-game boot/play validation is recorded. `func_800C316C` and most of the game remain assembly-backed; whole-game recovery is incomplete.

## Evidence hashes

- `research/func_800C4414_candidates.cpp`: `85b87b83180008058493c0c8e7b476c9e2571f8adce3f5d58441a51e8d31dcc9`
- `research/func_800C4414.ld`: `593d1e50f1715af00d5dcbe8455e1bc2da51a8731ede011db16d0811d661ef10`
- `tools/verify_func_800C4414.py`: `d408d27142a323e3256eb41e92b1ea4ae67887df1479b253fb1476aa2cb7206e`
- `build/research/func-800C4414-verification.json`: `170f55ac656cbe968dc71df81cd0ed6a2f5d0f89704b4309facab710055255df`
- `build/research/func_800C4414.elf`: `bbd492af13d16f3bd438b46cc597ad4238876c9e47b4fdca497e0f208d8a20fa`
- `tools/build_original.py`: `6939bef2be7cdbab5d3ac0ccb174bcb49c3f94934751736ff59c5a497be5fa61`
- `tools/build_full_game_inventory.py`: `bcae12ede178ed2beca9bd2881a749590596d75175ca11c4e493f36973a5ab41`
- `build/original-build/original_recovered_all.o`: `d178ed526cc4769f2e2262bdad13d506f650663deff6d0f61fb9ff1235c35178`
- `build/original-build/original_build_manifest.json`: `51b084fbf61b2fc627c92fc4be162d6aada1cfc9b244c831d0ded1c31ef69eca`
- `research/FULL_GAME_PROGRESS.json`: `5c1aa242893755e3a3c11f7ff5e8e29d4e5cc13a43a13e1e8a1382f2d05615c4`
- `research/MERGED_DECOMP_PROGRESS.json`: `c5c09167c48d0ae0f8dbe312adfea21c98e81fa020ed8db3dc5c02b612f856b6`
- `BASELINE_MANIFEST.json`: `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154` (unchanged)
- `baserom.dol`: GTJE5L rev 0 SHA-1 `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Next work

Continue recovering and verifying the resource-format branches in the 3,448-byte `func_800C316C`, with the caller `func_800BD8D0` and the assembly-derived call map at `research/func_800C316C_resource_dispatch_map.md`. The constructor `func_800CFDF8` is a substantial next dependency if its linked-list and descriptor paths can be covered. Continue across the rest of the game and original DOL/data layout; do not reduce the objective to this renderer path.
