# Whole-game decompilation checkpoint — 2026-10-18 bootstrap recovery

## Recovered startup routine

Added readable C++ for `APP_ParseTechnicalData__Fv` at `0x8000FE70` (304 bytes)
in `research/bootstrap_candidates.cpp`. It runs the technical-data parser,
publishes the returned block, initializes twelve player-record pointers,
copies the selected arena's four records into player slots 4–7, publishes the
remaining table pointers, and calls the record initializers in DOL order.

`tools/verify_bootstrap_technical_data.py` passes three differential cases
against DOL SHA-1 `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`, using arena indices
0, 2, and 5 with distinct table contents. Each case compares 188,416 bytes of
game-global state and 12,288 bytes of parsed-block state, checks all copied
arena records, and confirms the 18 initializer/parser calls and their
arguments. The allocator/parser (`func_8000FC94`) and record initializer
internals are deterministic recorded dependency doubles; this report verifies
the orchestration in `APP_ParseTechnicalData`, not those callees.

## Original-source integration and inventory

Added `research/bootstrap_candidates.cpp` to `tools/build_original.py`. The
successful original-source candidate build contains 106 source modules and
produces `build/original-build/original_recovered_all.o`; this relocatable
object is not a matching DOL. The inventory now records, per routine, whether
its candidate source is in the current bundle, and includes the startup
routine's intercepted dependency names.

Fresh inventory: 2,375 routines; 1,303 verified / 258,804 total code bytes,
including 238,388 / 771,668 game-specific bytes (30.89%) and 20,416 / 193,388
SDK/runtime bytes; 42 unverified source candidates / 2,860 bytes; 675 assembly
fallbacks / 498,460 bytes; and 355 SDK/runtime routines / 172,972 bytes. The
whole-game readable-source and behavioral-verification criteria remain
unfinished, as does Axis A instruction/data matching.

## Evidence hashes

| Artifact | SHA-256 |
| --- | --- |
| `research/bootstrap_candidates.cpp` | `0298a8f9bfa025e234607ed3664eecf0b014724a6ec0aaba6280f8a81a37cfb6` |
| `tools/verify_bootstrap_technical_data.py` | `86fcb92a2947ec073af7df00e72f63ce553648b8fd10e68111751203d86d8c26` |
| `tools/build_original.py` | `029eeb2647a5d39162c6c0405edacb3651198f6f6ebd1329ed9c89b3c1202083` |
| `tools/build_full_game_inventory.py` | `9933421c4483fe428040a54768714538a2c3ffa44f6933b02a728633774765f1` |
| `build/research/bootstrap_candidates.o` | `e2795366056b45d4fd823cca7271ea6914a3d1a37f1918bd2e08d7609c9b1596` |
| `build/research/bootstrap_candidates.elf` | `bc0285c136cb03d6ab06980da90e5b6e3dbd17469013c86693afbe8de2f6681a` |
| `build/research/bootstrap-technical-data-verification.json` | `c9d362f1e56db0ba51e711fcf0dc8bb74ccc0ec502941c46c2f063dcafca4ad7` |
| `build/original-build/original_recovered_all.o` | `04a838f4c084c7bb2130aec1841cdb690b2b49b891c7d56fe71081175d30b4a8` |
| `build/original-build/original_build_manifest.json` | `718a7553c3a8d28c5d73eb19ccb272fc7cc80d2942d32c02a1193b4d88b2ae71` |
| `research/FULL_GAME_PROGRESS.json` | `45b0d4b490fdd8a56f5a1afc3e7a7a233536c20ff367686162a441441c16b915` |
| `BASELINE_MANIFEST.json` | `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154` |

`BASELINE_MANIFEST.json` is unchanged. The primary PC port and original disc
assets remain untouched.

Files changed in this increment relative to the preserved baseline:
`research/bootstrap_candidates.cpp` (new),
`tools/verify_bootstrap_technical_data.py` (new),
`tools/build_original.py`, `tools/build_full_game_inventory.py`,
`research/FULL_GAME_PROGRESS.json`, `research/FULL_GAME_PROGRESS.md`,
`research/MERGED_DECOMP_PROGRESS.json`, `research/MERGED_DECOMP_PROGRESS.md`,
`WORKSPACE_STATUS.txt`, and `NEXT_STEPS.txt`. Generated ELF/object/report files
remain local under `build/` and are not source handoff content.

## Next work

Continue into the central `APP_Process__Fv` state machine at `0x8000D8D4` and
its event/loading paths. Recover complete branches or bounded callees with
high-level lifecycle value, compare against pristine DOL behavior, integrate
verified C/C++ into the relocatable source build, and refresh the inventory.
