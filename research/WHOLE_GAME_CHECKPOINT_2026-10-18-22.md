# Whole-game decompilation checkpoint - 2026-10-18 APP_Process state-0 ready branch

## Ready transition through frontend-stage setup

Added `APP_ProcessState0ReadyPrefix__Fv` in `research/app_process_candidates.cpp`. It covers the ready branch from state-0 entry through `0x8000DA64`: controller reset and poll, adjusted frontend virtual callback, readiness query, application-state transition to 1, frontend initializer call, and the second readiness result stored into the secondary frontend stage byte. Formatting and projection setup after this bound remain uncovered.

`tools/verify_app_process_state0_ready_prefix.py` passes eight differential cases across two frame-mask settings and four controller values. Both readiness calls return ready in this fixture set. The report compares service trace/order and arguments, adjusted callback `this`, game/frontend/application state, poll byte and stack boundary. Helper internals are return-only doubles.

All 13 inventoried APP_Process path slices passed against the final candidate revision: common prefix 12; state-0 readiness prefix 24; state-0 not-ready transition 8; state-0 ready stage setup 8; state 1 12; state-2 stage 0 4; state-2 stage 1 18; state-2 stages 2/3/4 54; state-2 stage 5 8; state 6 180; state 7 2,048; state 8 36. The original-source bundle and progress reconciliation passed. Its object is relocatable, not a matching DOL. All these pieces are path slices, so they add no function-count or byte-coverage credit.

Whole-game inventory remains 2,375 functions, 1,342 verified / 263,236 code bytes, 242,820 / 771,668 game-specific code bytes (31.47%), 673 assembly fallbacks. Both assignment axes remain incomplete.

Evidence hashes:

- Ready-prefix report: `3d3d8e591e35b8ea1a94d484f7263a3b7ab6ae72ba6c5820a19c300da6827ee5`
- Ready-prefix verifier: `75f7e076b1284cb1c844b2939d4659be5298e3c455ef17b4327db7accc495cef`
- Candidate source: `f7f2600798035196aaf00e5056ebd287f682b54e5e8755c148f83f69861ef39c`
- Inventory builder: `37020a5f3623504a0a9d9787e94c20867875e196c7da95dacf3eb2140211c73a`
- Candidate PPC object: `317ec38c6e8654079b6d3036c48dddb91ac0181e33bac9d9d0b9fb445bc5eead`
- Original-source object: `5364190da6a6f70514eaab7abd3eb1c26b0ad90dae3165f5ca50eef81e56a19c`
- Full progress JSON: `1fb709730e76678b96704cabfd62162b6fc8451229add0a2eef875b515423f17`
- Full progress Markdown: `c082b856b21f4188cc430747f020cf6a670c4117f76fc81bb268c6900b2c1a89`
- Reconciled JSON: `5f73c729f70efc867e6c3e94bbe0d6ca1b7999de439099c8e91a53580aefab4b`
- Reconciled Markdown: `d215dba2a94be9091c07261c69e818a978036c5d0c06c81c1c90290f0faaddcb`
- Baseline manifest unchanged: `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154`

## Next work

Continue the ready branch from formatting/projection setup, then recover the remaining top-level APP_Process states and broader game systems. Preserve the distinction between path proof and whole-function recovery.
