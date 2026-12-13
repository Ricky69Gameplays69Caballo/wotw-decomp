# Whole-game decompilation checkpoint - 2026-10-18 APP_Process state-5 stages 4 through 6

## Frontend resource handoff stages

Added readable path candidates for state-5 frontend stages 4, 5 and 6 in `research/app_process_candidates.cpp`:

- Stage 4 calls `func_8002F694` with the pointer stored at `game + 0x2D87C` and frontend byte `0x5BD`, then advances stage 4 to 5.
- Stage 5 calls `func_8000C440(game + 0xC0, 0x800F0EF4)`, then advances stage 5 to 6.
- Stage 6 calls `func_8000C440(game + 0xF0, 0x800F0F08)`, then advances stage 6 to 7.

The calls and data sources are taken from the DOL stage blocks; called helper internals remain outside these path claims. Each new DOL differential verifier passes 18 cases, comparing the call arguments, relevant game/frontend memory, state bytes and stack boundary. All 21 `verify_app_process_*.py` verifiers were rerun after the final candidate-source change and passed.

The inventory now records 21 APP_Process path slices, without treating them as complete functions or awarding them function/byte credit. The refreshed 109-module original-source build succeeded and reconciliation passed. The build output is still a relocatable object, not a matching DOL. Whole-function inventory remains 1,342 / 2,375 verified routines, 242,820 / 771,668 game-specific code bytes (31.47%), 673 assembly fallbacks / 496,724 bytes, 355 SDK/runtime routines / 172,972 bytes, and five unverified reconstructed entries / 164 bytes. Full-game recovery remains incomplete.

Evidence hashes:

- DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`; file SHA-256: `93067230ad68901dd41f56752dc431d6c6904f75cd85d754eeea619f982adc14`
- Stage-4 report / verifier: `83d7fe31c6e5198949e3bcc690b6694c574f02213ef228038d8be13bef9fc082` / `027bcf7a7bf979d5170adef2bcf19d3b837112de112532a50c4d36017da3d73d`
- Stage-5 report / verifier / ELF: `42de131e5f6fb0de7628fcd94ea469f88309b3312f769eb3549be365349f1f32` / `ce0ae02a7f90aff380b24f2163f5bab029a9bec1b911b115c8a65215341e1a6f` / `5a2a37b105f85063fc63b398a30b0792b278dbe70ef6fbcaecad24d4c35a6682`
- Stage-6 report / verifier / ELF: `b6f2886b0b5c105530a505944fa65b40b707620e05ddceb525a0b6d53a1cc610` / `c8d8a80f52a1f15ab1b24a0dbd1e3949c29b4b3251f0b069f4c4ae02a9ffadcc` / `5a2a37b105f85063fc63b398a30b0792b278dbe70ef6fbcaecad24d4c35a6682`
- Candidate source: `cd2ffb11e3ada064968990cb4497df747928948233df9bf2e7f38cb254bcf803`
- Inventory builder: `98c389460105511f04ceaedeca7bea2fd9537aed685d07e3bde6e82815d4e238`
- Candidate PPC object: `cd0f072c8f8eebb38df332147171773e9d560350413d4e1fca6c251d27737039`
- Original-source aggregate object: `c59d5aa00703eddf10521871c1babb4a1b24b1043a2d6521c74cd036b91aa21e`
- Full progress JSON / Markdown: `36b8e12380a90c335cc65e886fbc044da0661af19b8b5c7526d5e84ac0f3cb16` / `74f842c60552679e807964b0715d9b0dbc6ca967d23f06db5100b710261275cf`
- Reconciled progress JSON / Markdown: `5f73c729f70efc867e6c3e94bbe0d6ca1b7999de439099c8e91a53580aefab4b` / `d215dba2a94be9091c07261c69e818a978036c5d0c06c81c1c90290f0faaddcb`
- Baseline manifest unchanged: `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154`

Changed paths include the candidate source, three state-5 verifiers, inventory builder, refreshed verifier reports/ELFs and original-build outputs, refreshed progress artifacts, `WORKSPACE_STATUS.txt`, `NEXT_STEPS.txt`, and this checkpoint. `BASELINE_MANIFEST.json` remains unchanged.

## Next work

Recover state-5 stage 7's team-slot loop and continue tracing later stages into match initialization/gameplay. Continue broad source recovery and behavioral verification across the whole original executable; path-level APP_Process work alone is not completion.
