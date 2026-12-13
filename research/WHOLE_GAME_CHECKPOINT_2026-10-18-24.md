# Whole-game decompilation checkpoint - 2026-10-18 APP_Process state-3 match transition

## Gameplay to frontend match-loading transition

Added `APP_ProcessState3MatchTransition__Fv` and its entry path in `research/app_process_candidates.cpp`. The recovered path covers the unpaused state-3 branch where the frontend transition service reports ready, through `0x8000F0E8`. It resets and updates controller/input services, toggles the original transition flag at `0x801736D0`, calls match/frontend and audio services, broadcasts the event-manager notification, changes the application state to 4, and sets the frontend stage bytes to 0 and 2.

`tools/verify_app_process_state3_transition.py` passes 18 DOL differential cases across previous-state bytes, frontend stage values, and prior transition-flag values. It compares dependency call order/arguments, all tested game/frontend/state bytes, transition flag and stack boundary. The pause-mask and frontend-not-ready paths and later match-loop behavior are not included. Service internals remain return-only doubles.

The other 13 APP_Process path verifiers were rerun on the current candidate source and passed. The inventory contains 14 path slices, all without whole-function or byte-coverage credit. The original-source build and reconciliation passed. The build result remains a relocatable object rather than a matching DOL. Whole-game totals remain 2,375 functions, 1,342 verified / 263,236 code bytes, 242,820 / 771,668 game-specific code bytes (31.47%), and 673 assembly fallbacks. The full assignment remains unfinished.

Evidence hashes:

- State-3 transition report: `7c0d7f8225d001add696122ed18723672f7cfe5fbad93e4c5ed456d7e8bfc581`
- State-3 verifier: `87b49e300a5f2d94c6117b1a35568d0765d6b0ca0afadd59d1106ad9720cceb2`
- Candidate source: `418343bc2fd59824df60c5b7b675661b7e384a1662cb71c18e51de7b54b32fa4`
- Inventory builder: `936aca3fca606658bb5efeb2334609e3d3fffc79d83ecefbb96d045db93a892a`
- Candidate PPC object: `3305c0db0cbd2892b227cc7642c728648301d785376df8b9e7c3c9bbcfebd509`
- Original-source aggregate object: `f2c8f072b0566838deac92f700fee7762ab2c71aade741093e52d0ccea002359`
- Full progress JSON: `b6f5ff8ff1a380b24d837cbb5cc1361e51f14db7653f63f2a0d26c1c60eb35d4`
- Full progress Markdown: `4979bea055bb7f3b4d89118e32f8938ff680ca563182e07f374a93a358829a64`
- Reconciled progress JSON: `5f73c729f70efc867e6c3e94bbe0d6ca1b7999de439099c8e91a53580aefab4b`
- Reconciled progress Markdown: `d215dba2a94be9091c07261c69e818a978036c5d0c06c81c1c90290f0faaddcb`
- Baseline manifest unchanged: `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154`

Changed paths this increment: `research/app_process_candidates.cpp`, `tools/verify_app_process_state3_transition.py`, `tools/build_full_game_inventory.py`, refreshed path-verification reports/ELFs and candidate object under `build/research`, refreshed original-source build outputs under `build/original-build`, refreshed `research/FULL_GAME_PROGRESS.*` and `research/MERGED_DECOMP_PROGRESS.*`, `WORKSPACE_STATUS.txt`, `NEXT_STEPS.txt`, and this checkpoint. The baseline manifest remains untouched.

## Next work

Continue state 3 beyond the initial frontend-ready transition into the match loop and stage dispatch. Then cover the remaining top-level application states and continue across the executable.
