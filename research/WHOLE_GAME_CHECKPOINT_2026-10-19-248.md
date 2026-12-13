# Whole-game checkpoint 248 — renderer record registration

The active objective is continuing decompilation of the entire original Tom and Jerry: War of the Whiskers GameCube game. The attached goal prompt is treated as scope/workflow input and kept distinct from the user's request.

Recovered `func_800C4414` (92 bytes) as readable C. It ignores a null record; otherwise it initializes the embedded renderable object, appends the renderer record to the global display list at the current index, copies the current renderer state into record offset `0x90`, and increments the display-list count. Differential verification passed 47 pristine-DOL cases, including null, display-list indices 0–64, varied state words, constructor argument and exact record/list/counter memory. The constructor `func_800CFDF8` was intercepted at the same call boundary in both executions, so this verifies the registration helper, not the downstream constructor's behavior. The candidate is included in the original-source relocatable bundle and its report is hash-bound.

Original-source build succeeded. Inventory refresh and 13-input reconciliation succeeded. Current inventory: 1,470/2,385 routines verified; 289,720 total verified bytes including SDK/runtime; 269,304/771,668 game-specific code bytes (34.8989%); 560 assembly fallbacks (470,400 bytes); 355 SDK/runtime functions (172,972 bytes). The DOL build is still nonmatching, no boot/play validation is recorded, and `func_800C316C` remains assembly-backed. Whole-game recovery is incomplete.

## Evidence hashes

- `research/func_800C4414_candidates.cpp`: `85b87b83180008058493c0c8e7b476c9e2571f8adce3f5d58441a51e8d31dcc9`
- `research/func_800C4414.ld`: `593d1e50f1715af00d5dcbe8455e1bc2da51a8731ede011db16d0811d661ef10`
- `tools/verify_func_800C4414.py`: `282f250be40fa3c14e4b5f381b9fb634ed5f632166387fce8700b278669268e4`
- `build/research/func-800C4414-verification.json`: `903ca907fd6f8b87edb5f6fa4290ba5b005a615d3e3fcccc261de284214ac184`
- `build/research/func_800C4414.elf`: `bbd492af13d16f3bd438b46cc597ad4238876c9e47b4fdca497e0f208d8a20fa`
- `tools/build_original.py`: `6939bef2be7cdbab5d3ac0ccb174bcb49c3f94934751736ff59c5a497be5fa61`
- `tools/build_full_game_inventory.py`: `bcae12ede178ed2beca9bd2881a749590596d75175ca11c4e493f36973a5ab41`
- `build/original-build/original_recovered_all.o`: `d178ed526cc4769f2e2262bdad13d506f650663deff6d0f61fb9ff1235c35178`
- `build/original-build/original_build_manifest.json`: `51b084fbf61b2fc627c92fc4be162d6aada1cfc9b244c831d0ded1c31ef69eca`
- `research/FULL_GAME_PROGRESS.json`: `d9aa07af2024e210ad509bceb0aae1755c357a3f9abba514559dc4ef28a44481`
- `research/MERGED_DECOMP_PROGRESS.json`: `c5c09167c48d0ae0f8dbe312adfea21c98e81fa020ed8db3dc5c02b612f856b6`
- `BASELINE_MANIFEST.json`: `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154` (unchanged)
- `baserom.dol`: GTJE5L rev 0 SHA-1 `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Next work

Recover further format branches in the 3,448-byte `func_800C316C`, using the assembly-derived map at `research/func_800C316C_resource_dispatch_map.md` and realistic calls through `func_800BD8D0`. Continue across the remaining game systems and original DOL/data-layout work; no helper milestone replaces the whole-game objective.
