# Whole-game decompilation checkpoint - 2026-10-18 APP_Process state-5 stage 1 modes 2-5

## Match-mode metadata and team-slot cue payloads

Expanded `APP_ProcessState5Stage1__Fv` to cover modes 4/5 in addition to modes 2/3. The new branch walks the configured team slots and member counts, gathers each member byte into the audio cue payload, then sends the exact count and payload to the original service before advancing the stage. Existing conditional match-byte writes and controller reset remain covered. Other mode values and dependency internals remain outside the claim.

`tools/verify_app_process_state5_stage1.py` now passes 168 differential cases. It covers modes 2/3 and 4/5, two frame masks, conditional team-flag values, level values and match-byte payloads. Team-slot fixtures include zero, one, two and three slots; the trace normalizes pointer differences and compares exact payload bytes. All 15 other APP_Process path verifiers were rerun on the changed source and passed.

The inventory lists 16 path slices, with no function-count or byte-coverage credit. The 109-module original-source build succeeded and reconciliation passed. Its aggregate is a relocatable object, not a matching DOL. The whole-game inventory remains 1,342 of 2,375 functions verified and 31.47% of game-specific code bytes; 673 functions remain assembly fallbacks. Both completion axes and the full-game objective remain unfinished.

Evidence hashes:

- State-5 stage-1 report: `7e1d994bafe1d47e0dfbf36cc7c6addb0d45fa9daaacdfebbe3f25754b08363e`
- State-5 stage-1 verifier: `06420b1f28c957561561d326ae962438e0766a2c7a7459cedfb7fb82ec7b359a`
- Candidate source: `c72a2703761567cb62759b27153590aae2edcfb4b3bc1c39fda2e3e42c581771`
- Inventory builder: `6aa866102c7aff3bdfb12038277ac0958191ca1e44c70df940c7d3f2cd94b80f`
- Candidate PPC object: `c36549e9144fe1814113ab1569cbf7d45f1367e73d7a49edb6a7b833729db3a2`
- Original-source aggregate object: `719b4d8958e9b8a70289f19a24637ecb2e9927ea0a6e131b40db215a6abe42a8`
- Full progress JSON: `f3deb50333412d28caf6989fe2fb3ccf9b26aef7d3a957486f5d7919888fbc1f`
- Full progress Markdown: `9355cbc4ecb8ed624fba330232f575f687beb39bbb3cd18fe481996093a024c7`
- Reconciled progress JSON: `5f73c729f70efc867e6c3e94bbe0d6ca1b7999de439099c8e91a53580aefab4b`
- Reconciled progress Markdown: `d215dba2a94be9091c07261c69e818a978036c5d0c06c81c1c90290f0faaddcb`
- Baseline manifest unchanged: `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154`

Changed paths in this increment: `research/app_process_candidates.cpp`, `tools/verify_app_process_state5_stage1.py`, `tools/build_full_game_inventory.py`, refreshed `build/research` path reports/ELFs and candidate object, refreshed `build/original-build` outputs, refreshed `research/FULL_GAME_PROGRESS.*` and `research/MERGED_DECOMP_PROGRESS.*`, `WORKSPACE_STATUS.txt`, `NEXT_STEPS.txt`, and this checkpoint. `BASELINE_MANIFEST.json` remains unchanged.

## Next work

Continue state-5 stages for remaining match modes and follow their load paths into gameplay initialization. Then continue other APP_Process states and the broader executable. Keep path-level evidence separate from whole-function recovery.
