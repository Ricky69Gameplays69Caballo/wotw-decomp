# Whole-game decompilation checkpoint - 2026-10-18 APP_Process state-2 stages 0 and 3

## State-2 frontend path coverage

Added readable C++ recovery for state-2 stage 0 reset/event initialization and stage 3 frontend data loading in `research/app_process_candidates.cpp`. Stage 0 initializes mode services, resets event queues and heap, optionally invokes the special event virtual method with the original this adjustment and argument, clears the event pointer, and reaches the handler join. Stage 3 calls `LoadData(frontend, 1)` then advances the frontend stage byte through the shared increment.

The stage-0 differential passes 4 cases (frame-mask clear/set crossed with event absent/present). The combined stages 2/3/4 differential passes 54 cases across frame masks, selection bytes, and mode bytes. The stage-5 suite passes 8 cases. Together with the previous path branches, eight APP_Process path slices are now inventoried with zero function-count or byte-coverage credit. State-2 stage 1 and the full APP_Process routine remain incomplete.

After the latest shared source edit, all APP_Process path verifiers passed: common prefix 12; state 1 12; state-2 stage 0 4; stages 2/3/4 54; stage 5 8; state 6 180; state 7 2,048; state 8 36. Original-source build succeeded with 109 modules / 110 object artifacts. `original_recovered_all.o` is 1,614,752 bytes, SHA-256 `e6c337aeda07159d7d5e3bfbf77b96e515a7e0ca9403a6f71322bd5702ac660f`; it is a relocatable object, not a matching DOL. Reconciliation passed.

Whole-game inventory remains 2,375 functions, 1,342 verified functions / 263,236 code bytes, 242,820 / 771,668 game-specific code bytes (31.47%), and 673 assembly fallbacks. The attached work instruction requires both matching-binary and readable-source recovery, and neither is complete.

Evidence hashes:

- Stage-0 report: `68bb9f1172fcb5f4b3985c668c74fa4ed50aab60ea0a03a81dc28341a41724fc`
- Combined stages 2/3/4 report: `55ee2e71e504fcb08d6cdbddf83a5f9ba5774a21898c10f532b8b858590180d0`
- Candidate source: `1e6ca5f4e34617682f46d24aa96e8aca2c0bd6c6f1d1075c82f4b665fa25dc2e`
- Stage-0 verifier: `162f79ca06a4bfa33a99371588435d05299e3d87e4a2ff48938c0a55c2deb784`
- Stages verifier: `3b327f4d6c46cd2a932c9f22fd1ffc7979132af4940608888aadeb6c78614842`
- Candidate object: `4097d74b844a9d74fb5574be5dc4224fa581599db283fcc52746dba3d697a219`
- Original-source object: `e6c337aeda07159d7d5e3bfbf77b96e515a7e0ca9403a6f71322bd5702ac660f`
- Full progress JSON: `5dc5b0bb44756a44aad76d37987c6dcf65af3a6493af2053716a254e75c52cb6`
- Full progress Markdown: `c8f5e3a09b649fb92def8e68d8e9f10910085487d1adc58b103b97aaa8f586c1`
- Reconciled progress JSON: `5f73c729f70efc867e6c3e94bbe0d6ca1b7999de439099c8e91a53580aefab4b`
- Reconciled progress Markdown: `d215dba2a94be9091c07261c69e818a978036c5d0c06c81c1c90290f0faaddcb`
- Baseline manifest unchanged: `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154`

## Next work

Recover state-2 stage 1, then continue through all remaining APP_Process states and uncovered game systems. Keep the full-function inventory conservative until the whole function has matching source and differential evidence. Continue toward both assignment completion axes.
