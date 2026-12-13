# Whole-game decompilation checkpoint - 2026-10-18 APP_Process state-5 stage 0

## Match-load stage zero

Added the state-5 frontend stage-0 path in `research/app_process_candidates.cpp`. It resets the heap, conditionally invokes the special-event reset vtable slot with its original `this` adjustment and argument 3, clears the event pointer by storing stage 0, calls the frontend initializer, and advances the stage through the common frame tail.

`tools/verify_app_process_state5_stage0.py` (retained filename; its report and source-bound evidence identify state-5 stage 0) passes four DOL differential cases across both frame-mask settings and event pointer absent/present. The other 14 APP_Process path verifiers also passed after the source edit. The inventory contains 15 path slices with no whole-function or byte-coverage credit.

The 109-module original-source bundle rebuilt and reconciliation passed. The bundle output is a relocatable object, not a matching DOL. Whole-game coverage remains 1,342 of 2,375 functions and 31.47% of game-specific code bytes; 673 functions remain assembly fallbacks. Whole-function APP_Process and the full-game objective remain incomplete.

Evidence hashes:

- State-5 stage-0 report: `44642adb43363b445da4ea7024edd07fefe0a7a2a01d8feb94b705787f8c9011`
- Verifier: `572763719fedea317a21806abdd2626c6555505f4c31cd323b646faec1158898`
- Candidate source: `343c68de247ecc094a0b5aeeceeec58c0c7bf673ce42c6962992223cdc30b126`
- Inventory builder: `9430874fd51fa2e4931792b64cd460628cefc7b8f3196b1c63360e8af6de8cbf`
- Candidate PPC object: `ed77798095871dd327c5cc66d8fbaa83369bba53e67cdada6dbbd610d0a2915d`
- Original-source object: `29daa2e6724e5531a8b1960de07648eb51c5203712d36a8500941951f4cb7a32`
- Full progress JSON: `82b8ca1e6204ee7c08a075384ebd4c1d6d14cc896271772fa74982a45b82b084`
- Full progress Markdown: `a460ee6549bb6cb2a51b2300457b95991ac8fd169dca333ea11b330e57ce793b`
- Reconciled JSON: `5f73c729f70efc867e6c3e94bbe0d6ca1b7999de439099c8e91a53580aefab4b`
- Reconciled Markdown: `d215dba2a94be9091c07261c69e818a978036c5d0c06c81c1c90290f0faaddcb`
- Baseline manifest unchanged: `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154`

Changed paths in this increment: `research/app_process_candidates.cpp`, `tools/verify_app_process_state5_stage0.py`, `tools/build_full_game_inventory.py`, refreshed `build/research` verifier reports/ELFs and candidate object, refreshed `build/original-build` outputs, refreshed `research/FULL_GAME_PROGRESS.*` and `research/MERGED_DECOMP_PROGRESS.*`, `WORKSPACE_STATUS.txt`, `NEXT_STEPS.txt`, and this checkpoint. The baseline manifest remains untouched.

## Next work

Proceed through state-5 frontend stages and subsequent gameplay initialization, then continue remaining APP_Process states and whole-game systems. Keep path verification separate from full-function completion.
