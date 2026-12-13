# Whole-game decompilation checkpoint - 2026-10-18 APP_Process state-0 ready path

## Ready transition through the common frame tail

Extended the state-0 ready translation through the `0x8000F0E8` common-tail join. It advances application state and its mirrored state byte, initializes the frontend transition, obtains the secondary stage, zeros a 12-byte vector with the original DOL `memset` implementation, copies both camera vectors from the original constants, and calls the camera view-matrix service. The camera service itself is intercepted and recorded in the path differential; its matrix calculation remains outside this orchestration claim.

`tools/verify_app_process_state0_ready.py` passes eight cases across two frame-mask settings and four controller poll values. It compares service order/arguments, adjusted virtual callback, both readiness calls, state/global changes, camera input vector payloads, and stack boundary. All 13 previously inventoried APP_Process slices were rerun after the source edit and passed; the new ready path is the fourteenth record.

Original-source bundle build and progress reconciliation succeeded. The aggregate is a relocatable object, not a matching DOL. The whole-game function inventory remains 2,375 routines, 1,342 verified / 263,236 code bytes, 242,820 / 771,668 game-specific code bytes (31.47%), and 673 assembly fallbacks. Path evidence does not add function or byte credit. Both completion axes remain unfinished.

Evidence hashes:

- Ready-path report: `7ce6ba9d44892f26d83f1a6ec604ae11821a71df7a39032df0982c46f73cc6fa`
- Ready-path verifier: `57986131a79171aca52a56ddb4e52c4183bc68a8c981c5eaeb7022322c7b0efe`
- Candidate source: `9a3cb8fb9e0d7dc1ddf5cc68f5aaf937be2dd309d46d6e0201453ab624911e8f`
- Inventory builder: `de3e6ed450d789f195f56a24c98d02b1a5871920c9bc830989a1b50843d39947`
- Candidate PPC object: `b56111f14df39cb676cb5b6e40fa52f4f591098aa194f58d23f3d0e035bd47b8`
- Original-source aggregate object: `8735d00a05be9ce71f3892df54fcebb4ebac8790221e6acf96e29cf54f79b245`
- Full progress JSON: `49369d6da8b826211132ee5fd3b47ae6e65f330bda92ec5a3d47c10fa37a1ae4`
- Full progress Markdown: `3e03e3eab5bc0f71fd14fb4f52d5a874730b3e19710354d1f459e5069fb1480f`
- Reconciled progress JSON: `5f73c729f70efc867e6c3e94bbe0d6ca1b7999de439099c8e91a53580aefab4b`
- Reconciled progress Markdown: `d215dba2a94be9091c07261c69e818a978036c5d0c06c81c1c90290f0faaddcb`
- Baseline manifest unchanged: `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154`

Changed paths in this increment: `research/app_process_candidates.cpp`, `tools/verify_app_process_state0_ready.py`, `tools/build_full_game_inventory.py`, refreshed `build/research` verifier reports/ELFs and candidate object, refreshed `build/original-build` outputs, refreshed `research/FULL_GAME_PROGRESS.*` and `research/MERGED_DECOMP_PROGRESS.*`, `WORKSPACE_STATUS.txt`, `NEXT_STEPS.txt`, and this checkpoint. `BASELINE_MANIFEST.json` remains unchanged.

## Next work

Advance to the remaining top-level APP_Process states, beginning with state 3 match setup. Continue beyond these path slices into whole-function recovery and the rest of the game.
