# Whole-game decompilation checkpoint - 2026-10-18 APP_Process state-5 stage 1

## Match-mode metadata and audio cue

Added `APP_ProcessState5Stage1__Fv` and its path entry in `research/app_process_candidates.cpp`. For frontend stage 1 and match modes 2/3, the translation applies the original conditional team metadata writes, clears controller state, assembles four match bytes, calls the audio cue service with the match level and advances the frontend stage through the shared tail. Other match modes remain uncovered by this candidate.

`tools/verify_app_process_state5_stage1.py` passes 48 DOL differential cases across frame-mask values, modes 2/3, team flag values, match-byte payloads and level values. The trace compares the four payload bytes rather than pointer identity, plus controller/audio call arguments, match/game memory, frontend stage, application state and stack boundary. Dependency internals use return-only hooks and remain outside the path claim.

All 15 earlier APP_Process path verifiers were rerun after the source change and passed. The inventory now has 16 verified path slices with no function-count or byte-coverage credit. Original-source build and reconciliation passed. The build output is still a relocatable object, not a matching DOL. Whole-game progress remains 1,342 of 2,375 functions verified and 31.47% of game-specific code bytes; 673 functions remain assembly fallbacks. The whole-game assignment remains incomplete.

Evidence hashes:

- State-5 stage-1 report: `d64ffb103d2c6e50f3defee9e571ed2f3fda8ead1656b048d162601795e0c00f`
- State-5 stage-1 verifier: `305bcba88254cf9d1672406e55e9c897fef07031f89866d0687e635819500e85`
- Candidate source: `931f7e08113a146774105b83eff6184b9606469a218d8ef1b7b153407215954e`
- Inventory builder: `cdb1dcd75b02e3d096b715d514f49c50883fb74e103c91226b01c327ca31223c`
- Candidate PPC object: `f9cf20090bd453f556d9d96a310dac6c65d93688c8d1c017e4236d3c3f7e4bee`
- Original-source aggregate object: `171682323a227df590a802715cb671481f6154769f61ef5ea4be80e582e7c0a2`
- Full progress JSON: `30e568c6eb68b9003f4f6b62db22b6b8faf82320248c804378a981afcd1eaaaa`
- Full progress Markdown: `55ab9ca7c4944462b3bbb1c81fc2c4d635efaf59b9c66345dd8095d7f186a9ac`
- Reconciled progress JSON: `5f73c729f70efc867e6c3e94bbe0d6ca1b7999de439099c8e91a53580aefab4b`
- Reconciled progress Markdown: `d215dba2a94be9091c07261c69e818a978036c5d0c06c81c1c90290f0faaddcb`
- Baseline manifest unchanged: `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154`

Changed paths this increment: `research/app_process_candidates.cpp`, `tools/verify_app_process_state5_stage1.py`, `tools/build_full_game_inventory.py`, refreshed `build/research` verifier reports/ELFs and candidate object, refreshed `build/original-build` outputs, refreshed `research/FULL_GAME_PROGRESS.*` and `research/MERGED_DECOMP_PROGRESS.*`, `WORKSPACE_STATUS.txt`, `NEXT_STEPS.txt`, and this checkpoint. `BASELINE_MANIFEST.json` is unchanged.

## Next work

Continue state-5 stages for other modes, then follow the match-loading branch into gameplay initialization. Continue the remaining APP_Process states and broader game systems, keeping path-level evidence separate from full-function recovery.
