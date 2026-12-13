# Whole-game decompilation checkpoint - 2026-10-18 APP_Process state-5 stage 1 all branches

## Full stage-1 audio cue selection

Expanded `APP_ProcessState5Stage1__Fv` to represent each branch after the initial mode-specific setup: modes 2/3 use a four-byte fixed payload; modes 4/5 aggregate member bytes across team slots; all other mode values use the two- or three-byte default payload according to the special team flag. Each branch clears controller input, calls the cue service with the correct count/payload, and advances the frontend stage through the common tail.

`tools/verify_app_process_state5_stage1.py` passes 264 DOL differential cases across all mode branches, two frame masks, team flags, levels, fixed payload values and variable team-slot counts (0-3). The call trace normalizes stack pointers and compares the exact byte payload. Other dependency internals remain outside the orchestration claim.

All 15 other APP_Process path verifiers were rerun on the final source and passed. The inventory has 16 path slices and assigns none whole-function or byte-coverage credit. The 109-module original-source build and progress reconciliation passed. The aggregate remains a relocatable object, not a matching DOL. Whole-game coverage remains 1,342 of 2,375 functions, 31.47% of game-specific code bytes, with 673 assembly fallbacks. The overall assignment remains in progress.

Evidence hashes:

- Stage-1 all-branches report: `03a72a920ef545ba0f6e6b558ee60513b18605b5ec482c46af0d526652d0db28`
- Stage-1 verifier: `b7fe478f3846ac16587e41fe97ea137457b5730fd705bf3fe034a2c377ced57a`
- Candidate source: `f69b1693bc62e6171d3a42a92090279ed8711cd90db23d58540397ea7fd5df1f`
- Inventory builder: `7a0bc4edae39970b16bc519dac868fb38190849c5cb40a7f21f1a9f47ebee23c`
- Candidate PPC object: `c543baccfafd3b88411583f78d8b2c339303b8e8dc7a6bdf8346941c08a16cdb`
- Original-source aggregate object: `4f4d6b0df2ce8a39402cce119558e311e46e7018109ee408d0c4261dda048ecf`
- Full progress JSON: `cc2f8a6602cd1c3de0bfb88b27f06260a20e94a9efae1aa30db41ed397e7d9d7`
- Full progress Markdown: `c78db4ebab5b0ac6a32bf421aaa7579c217dc3f475aee57d4c449418544d536e`
- Reconciled progress JSON: `5f73c729f70efc867e6c3e94bbe0d6ca1b7999de439099c8e91a53580aefab4b`
- Reconciled progress Markdown: `d215dba2a94be9091c07261c69e818a978036c5d0c06c81c1c90290f0faaddcb`
- Baseline manifest unchanged: `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154`

Changed paths this increment: `research/app_process_candidates.cpp`, `tools/verify_app_process_state5_stage1.py`, `tools/build_full_game_inventory.py`, refreshed `build/research` path reports/ELFs and candidate object, refreshed `build/original-build` outputs, refreshed `research/FULL_GAME_PROGRESS.*` and `research/MERGED_DECOMP_PROGRESS.*`, `WORKSPACE_STATUS.txt`, `NEXT_STEPS.txt`, and this checkpoint. `BASELINE_MANIFEST.json` remains untouched.

## Next work

Advance through state-5 stages after stage 1, then trace into gameplay initialization and the remaining application states. Continue broader whole-game recovery and matching-build analysis; path slices do not complete the enclosing function.
