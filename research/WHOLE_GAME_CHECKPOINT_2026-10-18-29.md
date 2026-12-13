# Whole-game decompilation checkpoint - 2026-10-18 APP_Process state-5 stage 2

## Match-screen resource loading

Added `APP_ProcessState5Stage2__Fv` and its full path wrapper in `research/app_process_candidates.cpp`. DOL disassembly confirms state-5 frontend stage 2 calls `func_8000C440(game + 0x90, 0x800F0E90)` and `func_8000AB50(game + 0x514)`, then branches to the shared tail. The shared tail increments the frontend stage from 2 to 3. An initial differential failure exposed this increment; the candidate was corrected before final verification.

`tools/verify_app_process_state5_stage2.py` passes 18 DOL differential cases. It compares call traces, game/frontend/state memory, stage increment, and stack boundary. Dependency functions are return-only doubles, so their internal effects are outside this path claim. All 17 `verify_app_process_*.py` verifiers passed after the source change.

The path slice is included in `tools/build_full_game_inventory.py`; it does not add whole-function or byte-coverage credit. The refreshed 109-module original-source build succeeded and progress reconciliation passed. The output remains a relocatable object, not a matching DOL. Inventory remains 1,342 / 2,375 routines reconstructed and verified, 242,820 / 771,668 game-specific code bytes (31.47%), 673 assembly fallbacks / 496,724 bytes, and 355 SDK/runtime routines / 172,972 bytes. Five reconstructed entries (164 bytes) remain unverified. The overall goal is incomplete.

Evidence hashes:

- DOL: SHA-1 `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`; file SHA-256 `93067230ad68901dd41f56752dc431d6c6904f75cd85d754eeea619f982adc14`
- Stage-2 report: `127760b4e451f28c759b54eeeb8eba50a79b15ef80b8c45b89628a442f7fb827`
- Stage-2 verifier: `8b0be684c980769e76b08be2d47bee855faa805394eafe8b977e232e96973358`
- Candidate source: `e20cf8c50bd4b619ebc213e2b11530709b589e372044c963fe2b12725cc36d48`
- Inventory builder: `72402985cc7a170180ddaa10a27a6ae35784c4cbcacec26b22a283ef3ee6ffb4`
- Candidate PPC object: `859e21e23cd3f43d191833e466d6be68a7fe8d69b2cac39dab418d51b6a4236d`
- Stage-2 verification ELF: `f85507d640e06fcd593a176fddebf715d008236101848661014cd7910f5a897d`
- Original-source aggregate object: `2068af1e57b064974ee51abecabd00630cecca8852d10bf609596491b3d78d2b`
- Full progress JSON: `af9ee01630033ccc3199772738a1f7fb33549365c490f7b6427122d3b943e352`
- Full progress Markdown: `cc22b0a34e74ecea9790cb09bb263cafd7e9e2f200cac982bc8a9aa66899dbdd`
- Reconciled progress JSON / Markdown unchanged: `5f73c729f70efc867e6c3e94bbe0d6ca1b7999de439099c8e91a53580aefab4b` / `d215dba2a94be9091c07261c69e818a978036c5d0c06c81c1c90290f0faaddcb`
- Baseline manifest unchanged: `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154`

Changed paths include `research/app_process_candidates.cpp`, `tools/verify_app_process_state5_stage2.py`, `tools/build_full_game_inventory.py`, refreshed path reports/ELFs and original build outputs, refreshed progress reports, `WORKSPACE_STATUS.txt`, `NEXT_STEPS.txt`, and this checkpoint. The baseline manifest remains untouched.

## Next work

Continue state-5 frontend stages, especially the stage-3 load path, then trace match initialization and gameplay handoff. Keep examining other major game systems; path verification does not finish the parent APP_Process routine or whole-game recovery.

