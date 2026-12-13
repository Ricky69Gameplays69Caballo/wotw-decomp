# Whole-game decompilation checkpoint - 2026-10-18 APP_Process state-5 stage 11

## Team/player setup and stage transition

Recovered `APP_ProcessState5Stage11__Fv` and its path wrapper in `research/app_process_candidates.cpp`, covering the stage-11 branch from DOL `0x8000E344` through the shared stage increment at `0x8000EAA8`. It prepares player colors and progression, computes cross-team duplicate-character flags, initializes player records with the original 11-argument call layout, constructs up to three player pointers per team, calls team linking/cleanup services, and advances the frontend stage from 11 to 12. The routine retains readable C++ source; it is not a complete APP_Process function replacement.

The DOL differential verifier passes 648 cases. Cases vary team layouts (0–4 players across up to 4 teams), frontend mode, shared color, progression-helper return, link flags and the common frame mask. The verifier compares ordered calls and arguments, per-player stack arguments, player pointer arrays, game/frontend/state memory and stack restoration through the common-tail join. Called game-service internals are fixture stubs; their implementations are outside this caller-path verification claim. Compiler-generated `memset` used to initialize candidate locals is emulated as a support primitive and excluded from the semantic service trace.

All 26 current `tools/verify_app_process_*.py` verifiers pass. The inventory contains 26 path-level APP_Process slices; this work does not add whole-function instruction-byte credit. The original-source build succeeds across 109 source modules and produces a relocatable object, not a matching DOL. Progress reconciliation succeeds. Whole-function inventory remains 1,342 / 2,375 routines verified, 242,820 / 771,668 game-specific code bytes (31.47%), 673 assembly fallbacks / 496,724 bytes, 355 SDK/runtime routines / 172,972 bytes, and five unverified reconstructed entries / 164 bytes. Readable whole-game recovery and the full matching build remain unfinished.

Evidence hashes:

- DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`; file SHA-256: `93067230ad68901dd41f56752dc431d6c6904f75cd85d754eeea619f982adc14`
- Stage-11 report: `3a30ea98fca5cb8505f21cfa5742999e3ef0eca20a5d18d572228abe6dd400f7`
- Stage-11 verifier: `d569af164be7b67186f8964ef4206bd1571d390e5d58a540b3a89c6309aacef2`
- Stage-11 verification ELF: `1049816a78602793cb6780a43b7860c443e93b6acde9e7217d2c5837bf186c72`
- Candidate source: `193f9174b9bda15e5734288609a9fb223d96eabc6a24e20d55ad5d20db039ee6`
- Inventory builder: `ea5ee702eccb25fc319a05074352f51e2743a0e78d0c15e5c5208e2908da1cf7`
- Candidate PPC object: `c4edf41b468ef50de6441963bc45ecb91a7b72f871002bbabae2b1ca7fa58e63`
- Original-source aggregate object: `fc36ed4ee6448fd7173e7ae9fe77401401d3517bd2d60aa7f8ed1dd503182341`
- Full progress JSON / Markdown: `31d89e9a5cbd12417b778078d89af46f641514350974e17b4f054c34a60b9b5e` / `009a7f023c83e437a73e1b57eff1ac2e2cdce2a54209303519e777002acbcfcc`
- Reconciled progress JSON / Markdown: `5f73c729f70efc867e6c3e94bbe0d6ca1b7999de439099c8e91a53580aefab4b` / `d215dba2a94be9091c07261c69e818a978036c5d0c06c81c1c90290f0faaddcb`
- Baseline manifest unchanged: `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154`

Changed paths include the candidate source, stage-11 differential verifier, inventory builder, stage-11 report/ELF and refreshed candidate object, original build output/manifest, refreshed full and reconciled progress artifacts, `WORKSPACE_STATUS.txt`, `NEXT_STEPS.txt`, and this checkpoint. The baseline manifest remains unchanged.

## Next work

Continue with the state-5 stage-12 transition block beginning at DOL `0x8000EAC4` (branch through approximately `0x8000EC98`), then follow the frontend-to-match/gameplay transition. Continue across player/combat, battle rules, arena events, frontend, audio, runtime and full executable/data-layout recovery rather than treating APP_Process coverage as the whole-game objective.
