# Whole-game decompilation checkpoint - 2026-10-18 APP_Process state-5 stage 7

## Team-member blur-resource iteration

Added `APP_ProcessState5Stage7__Fv` and its path wrapper in `research/app_process_candidates.cpp`. The DOL iterates frontend team slots and each slot's member count, reads the selected member byte, formats `GFX\\SFX\\M_BLURS\\%s` with the matching 14-byte-stride name table entry, and requests the formatted resource into a cumulative player slot at `game + 0x120 + playerIndex * 0x30`. `playerIndex` advances across team boundaries and wraps to 8 bits, matching the observed DOL behavior. The common tail advances stage 7 to 8.

`tools/verify_app_process_state5_stage7.py` passes 24 DOL differential cases and compares 144 resource-load calls, including exact formatted strings, pointer arguments, game/frontend/state memory and stack boundary. It executes the original DOL's `sprintf` implementation in both runs; only `func_8000C440` is replaced with a recorder/return stub. The harness initializes the original SDA registers required by `sprintf`. An initial comparison caught and corrected the cumulative player-slot indexing across multiple teams.

All 22 APP_Process path verifiers pass against the current source. The inventory records 22 path slices and does not grant this stage whole-function or byte-coverage credit. The refreshed 109-module original-source build succeeded and reconciliation passed; output remains a relocatable object, not a matching DOL. Whole-function inventory remains 1,342 / 2,375 routines verified, 242,820 / 771,668 game-specific code bytes (31.47%), 673 assembly fallbacks / 496,724 bytes, 355 SDK/runtime routines / 172,972 bytes, and five unverified reconstructed entries / 164 bytes. The full-game objective remains incomplete.

Evidence hashes:

- DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`; file SHA-256: `93067230ad68901dd41f56752dc431d6c6904f75cd85d754eeea619f982adc14`
- Stage-7 report: `438e4c8fbeb045947d0107eb63375ab67921ae1981cf85a5683f2ec8a3f7d05a`
- Stage-7 verifier: `5cfcb807d64082363ef939fe9621331400a59ae62f907d68b70416d6345e4ba5`
- Stage-7 verification ELF: `f6af7af5b1f4517f92ac2ea209f02581b98ff7234fb0245ee7f177fe147ccd30`
- Candidate source: `9f2773844616756183948313e99c8e1653e9e97c491ed626cddee9f25d2671e1`
- Inventory builder: `5025e7ce7fe1f3f88f4e9f2a5baae1f756bc71631e926626e99f9bf9c2e51955`
- Candidate PPC object: `4afaf05a61925210e787c738c9d76ccadec685db3da5677560cb1a558f24dfe0`
- Original-source aggregate object: `aa37164b9b17a301c8064c84d4800062743fb5c437af32c2c6d8e655bf43e209`
- Full progress JSON / Markdown: `9890b40335500ffda426c612e44d8ac2c3a620304716e3cf22521a1d45a74760` / `f561daa15c3637afb6532dd2594a0def48a879100956f2186410e3c07b11e641`
- Reconciled progress JSON / Markdown: `5f73c729f70efc867e6c3e94bbe0d6ca1b7999de439099c8e91a53580aefab4b` / `d215dba2a94be9091c07261c69e818a978036c5d0c06c81c1c90290f0faaddcb`
- Baseline manifest unchanged: `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154`

Changed paths include the candidate source, stage-7 verifier, inventory builder, refreshed APP_Process reports/ELFs and original-build outputs, refreshed progress artifacts, `WORKSPACE_STATUS.txt`, `NEXT_STEPS.txt`, and this checkpoint. `BASELINE_MANIFEST.json` remains unchanged.

## Next work

Continue stage 8 and later frontend setup, then trace the resource-loading sequence into match initialization and gameplay. Keep advancing broad readable C/C++ recovery across the executable; path-level recovery is only partial evidence.
