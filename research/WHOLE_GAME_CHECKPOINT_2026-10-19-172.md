# Whole-game decompilation checkpoint 172 — 2026-10-19

## Recovery increment

Added the state-5 bomb timer/audio path in `research/environment_state5_bomb_timer_path.cpp`. For objects classified as bombs with a nonzero 32-bit timer, it obtains the channel from the game context, passes the object's timer ID and low byte of unsigned `timer / interval` to the audio dispatcher, then decrements the timer and rejoins the common tail. The full original-DOL 50-entry loop differential passes 2,376 cases across every object slot, timer/interval boundaries, randomized and multi-object fixtures, exact classifier/audio call arguments and order, full environment memory, preserved GPR/FPR state, and stack. The bomb classifier and timer-sound dispatcher are isolated dependencies; timer-zero explosion/deactivation remains excluded.

The new candidate is integrated into the original-source bundle. All 18 tracked CEnvironment path segments are current and verified, but remain partial and add no full-routine or byte coverage. The existing state-5 non-bomb path (614 cases) remains separately verified. Original-source build succeeds; inventory/reconciliation pass across 13 inputs. Inventory remains 1,396/2,381 verified routines, 275,080/771,668 game-specific bytes (33.0018%), 630 assembly fallbacks/485,040 B, and 355 SDK/runtime routines/172,972 B.

The build output is relocatable and is not a matching DOL. No boot/play validation was run. DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`; baseline manifest SHA-256: `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154`.

## Evidence hashes (SHA-256)

- `research/environment_state5_bomb_timer_path.cpp` — `7f672376dc7362e976cf68b906a0cdc3f822e05dca5f7c418aa3ed23e30bc405`
- `research/environment_state5_bomb_timer_path.ld` — `fdb54ab8a3f2b3fc44521cafd17ac8dd51aec638b3491c92801288c35b9024ba`
- `tools/verify_environment_state5_bomb_timer_path.py` — `b76063905b6955564d7a45a74ab742eba58072f739b056a46b4539a16e2b39e7`
- `tools/build_original.py` — `b2e4d8eb516d1d59f85531e4d23197c0112cd5e22e9e8b6635dd6f1bf7f2e269`
- `tools/build_full_game_inventory.py` — `618cd3cfbd92345b48e00e9c348f99cfde0e66061033ecb768b1c457415af9d1`
- `build/research/environment-state5-bomb-timer-path-verification.json` — `4702af5f323fc5fd91d808bae367e5e32486422dd4701c7aaa8dde099eca1d5e`
- `build/original-build/original_recovered_all.o` — `3764eddd6a4bc21d5fa7929d6d487e64b11f3ba6e7def59aa967887f692f284a`
- `build/original-build/original_build_manifest.json` — `d14aca0e5ddca27c348e1a4eb8d0694b166cc7b17bfc212a996d98220ebb890c`
- `research/FULL_GAME_PROGRESS.json` — `cfeb041a958b695721808960818ea5f9e63fe819bfce642d352f3fd8f73e5e6b`
- `research/MERGED_DECOMP_PROGRESS.md` — `24c0637934370cb1e49fcb7e62380cd2e48c7c2264430f8581ae8f8004465478`

## Changed paths relative to preserved baseline

- `research/environment_state5_bomb_timer_path.cpp`, `research/environment_state5_bomb_timer_path.ld`
- `tools/verify_environment_state5_bomb_timer_path.py`, `tools/build_original.py`, `tools/build_full_game_inventory.py`
- `build/research/environment-state5-bomb-timer-path-verification.json`
- `research/FULL_GAME_PROGRESS.json`, `research/FULL_GAME_PROGRESS.md`, `research/MERGED_DECOMP_PROGRESS.md`
- `build/original-build/original_recovered_all.o`, `build/original-build/original_build_manifest.json`
- `WORKSPACE_STATUS.txt`, `NEXT_STEPS.txt`, this checkpoint

## Next work

Recover the timer-zero bomb explosion/deactivation logic, including arena-specific effects and player/audio calls; then continue state-6 collision/physics with complete external fixtures. Keep path-level claims separate from complete routine reconstruction, and continue the remaining whole-game systems and matching-build work.

Whole-game decompilation remains active and incomplete.
