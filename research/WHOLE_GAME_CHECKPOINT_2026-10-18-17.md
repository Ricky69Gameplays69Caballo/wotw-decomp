# Whole-game decompilation checkpoint - 2026-10-18 APP_Process state-2 stage 0

## Reset and special-event path

Added a readable C++ translation for APP_Process state-2 stage 0 in `research/app_process_candidates.cpp`. The path resets two game mode fields, calls the mode initializer, resets event queues and the memory heap, conditionally dispatches the special-event virtual method with its this adjustment and argument 3, clears the event pointer, and continues through the state-2 handler join at `0x8000DF1C`.

`tools/verify_app_process_state2_stage0.py` passes four differential cases: frame-mask clear/set crossed with special event absent/present. The cases compare service order and arguments, virtual dispatch, mode fields, event-pointer clear, application state, and stack boundary. Service internals use return-only doubles and remain outside this path-level claim.

All seven prior APP_Process path verifiers were recompiled and rerun after the shared C++ source edit: prefix 12; state 1 12; state-2 stages 2/4 36; state-2 stage 5 8; state 6 180; state 7 2,048; state 8 36. All pass. The original-source object rebuilt with 109 modules / 110 artifacts; it is still a relocatable object, not a matching DOL. Object size 1,615,144 bytes, SHA-256 `e654fbaece0bd623af7645a6471e11df1faf1bfd069de92a449d08f847607eb6`.

The whole-game inventory still has 2,375 functions, 1,342 verified functions / 263,236 code bytes, 242,820 / 771,668 game-specific code bytes (31.47%), and 673 assembly fallbacks. Eight APP_Process path slices are tracked with no function-count or byte-coverage credit. `APP_Process__Fv` and the rest of the game are unfinished.

Evidence hashes:

- Stage-0 report: `5068b89951b067fb3be15f4e1b441bea117dea63660b68c1d43abf8010cf6fcb`
- Stage-0 verifier: `162f79ca06a4bfa33a99371588435d05299e3d87e4a2ff48938c0a55c2deb784`
- Candidate source: `396fa9ec767396bfd6848ac85a163c19c90c91dc54e26326f247e912eb35b728`
- Candidate object: `4028bb721f3255b0271fd847fcf4136aa501fd1625913d69601ecd7e86b864ac`
- Original-source object: `e654fbaece0bd623af7645a6471e11df1faf1bfd069de92a449d08f847607eb6`
- Progress JSON: `dcc6c965642181e02ee0e63669c33e099207a6236a09419c666feb09ce33b61d`
- Progress Markdown: `d32e499eb8d8a846cbf6c8018c20dbbb220470b153bc94369368c9d50a44979b`
- Reconciled JSON: `5f73c729f70efc867e6c3e94bbe0d6ca1b7999de439099c8e91a53580aefab4b`
- Reconciled Markdown: `d215dba2a94be9091c07261c69e818a978036c5d0c06c81c1c90290f0faaddcb`
- Baseline manifest unchanged: `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154`

Reconciliation initially caught a Windows-1252 en dash in the newly added source comment. It was corrected to UTF-8, all eight path verifiers were rerun against the final source, and reconciliation then passed.

## Next work

Continue state 2 frontend stages 1 and 3, then proceed through the remaining APP_Process states and the full executable. Keep path-level and whole-function credit separate. Both completion axes remain unfinished.
