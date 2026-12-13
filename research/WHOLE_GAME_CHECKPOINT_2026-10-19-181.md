# Whole-game decompilation checkpoint 181 - 2026-10-19

## Recovery increment

Recovered the complete 64-byte frontend initialization wrapper `func_800ABF90` at 0x800ABF90 as readable C. It performs heap initialization, resource registration with ID 0x19 and descriptor 0x800ABF40, then screen initialization with 0x40. Pristine-DOL differential execution passes 32 seeded register contexts, checking all three external calls in order and their actual arguments, plus preserved callee-saved GPR/FPR state and stack. External services are intercepted at their call boundaries; the routine has no other observed memory effects.

Integrated the candidate into the original-source relocatable bundle and whole-game inventory. Build, inventory generation and reconciliation across 13 inputs pass. The inventory now records 1,397 fully verified routines. Total verified code is 275,144 bytes, including 20,416 SDK/runtime bytes; game-specific verified code is 254,728/771,668 bytes (33.0101%). Assembly fallback is 629 functions/484,976 bytes; SDK/runtime is 355 functions/172,972 bytes. This advances both full-function readability and the game-code byte count by 64 bytes. The candidate has not been checked for instruction matching. No boot/play validation was run and the relocatable object is not a matching DOL. The whole-game assignment remains active and incomplete.

DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`. Baseline manifest SHA-256: `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154`.

## Evidence hashes (SHA-256)

- `research/frontend_bootstrap_wrapper_candidates.cpp` - `a100132b276e773e1c9cb866362a0a73134b4d37371cc2d8b2a2611aa697d6d4`
- `research/frontend_bootstrap_wrapper_candidates.ld` - `f6c62b2b789af7c5f11baf12da0effd3d85686f58155f4455e8c8a2275e49a6e`
- `tools/verify_frontend_bootstrap_wrapper.py` - `fb25b1a6fdefe749eb0c47d5e27bfdce8d4b81abbcd69ef77cd752b1bfffc166`
- `tools/build_original.py` - `60bf800c0a07c4cc3d7f09c82b1958915cb3c2c3db53b78095d7378cc2716917`
- `tools/build_full_game_inventory.py` - `e2bc6def70f63415bffe734402f4492663ec19bcd307766e5f9d8ef9b4745970`
- `build/research/frontend-bootstrap-wrapper-verification.json` - `ac2e8a3b3de3a2f90b585a171918840f688d2e94ab18031b66565d3902490880`
- `build/original-build/original_recovered_all.o` - `c0d5e878e6726aab2f9d7ea9cebbc6c170ac8cf626bc281a7cf317d250b1aee5`
- `build/original-build/original_build_manifest.json` - `585499efc94b91ab20df93bd52ca0e8d2a675020646c2255b366ae244e3cbe10`
- `research/FULL_GAME_PROGRESS.json` - `c687ce79fcc2e07c628352ff9603e496cf220b02e58c645af49d464f992ceeeb`
- `research/MERGED_DECOMP_PROGRESS.md` - `c53578e46b62ba4d74a78c292e806208d81162fea3bfe3c9b4598c76b14166cc`
- `baserom.dol` - `93067230ad68901dd41f56752dc431d6c6904f75cd85d754eeea619f982adc14`
- `BASELINE_MANIFEST.json` - `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154`

## Changed paths relative to preserved baseline

- `research/frontend_bootstrap_wrapper_candidates.cpp`, `.ld`
- `tools/verify_frontend_bootstrap_wrapper.py`
- `tools/build_original.py`, `tools/build_full_game_inventory.py`
- `build/research/frontend-bootstrap-wrapper-verification.json`
- `research/MERGED_DECOMP_PROGRESS.md` - `c53578e46b62ba4d74a78c292e806208d81162fea3bfe3c9b4598c76b14166cc`
- `build/original-build/original_recovered_all.o`, `build/original-build/original_build_manifest.json`
- `WORKSPACE_STATUS.txt`, `NEXT_STEPS.txt`, this checkpoint

## Next work

Continue broad frontend/progression recovery and instruction matching around this initialization path. In parallel address the larger uncovered combat, animation, rendering, arena, audio/runtime, and executable-layout ranges; do not treat this routine or the existing subsystem increments as whole-game completion.

Whole-game decompilation remains active and incomplete.
