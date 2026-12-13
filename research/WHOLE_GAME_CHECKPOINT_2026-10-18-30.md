# Whole-game decompilation checkpoint - 2026-10-18 APP_Process state-5 stages 2 and 3

## Match-screen and frontend-parameter stages

Added `APP_ProcessState5Stage2__Fv` and `APP_ProcessState5Stage3__Fv` with path wrappers in `research/app_process_candidates.cpp`. DOL stage 2 calls `func_8000C440(game + 0x90, 0x800F0E90)` and `func_8000AB50(game + 0x514)` before the common tail advances stage 2 to 3. Stage 3 passes frontend byte `0x5BD` to `func_8000FFA0`; the common tail advances stage 3 to 4. These descriptions cover only the observed orchestration; helper internals remain outside the claims.

Both new path verifiers pass 18 differential cases against the pristine DOL. They compare call traces/arguments, relevant game and frontend memory, state bytes and stack boundary. After the final source edit, all 18 `verify_app_process_*.py` verifiers were rerun and passed. The stage-2 report was refreshed to bind it to the current candidate source.

The inventory now records 18 APP_Process path slices; these do not receive whole-function or byte-coverage credit. The refreshed 109-module original-source build succeeded and reconciliation passed. Its aggregate remains a relocatable object, not a matching DOL. Inventory remains 1,342 / 2,375 routines reconstructed and verified; 242,820 / 771,668 game-specific code bytes (31.47%); 673 assembly fallbacks / 496,724 bytes; 355 SDK/runtime routines / 172,972 bytes; and five unverified reconstructed entries / 164 bytes. The whole-game objective remains unfinished.

Evidence hashes:

- DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`; file SHA-256: `93067230ad68901dd41f56752dc431d6c6904f75cd85d754eeea619f982adc14`
- Stage-2 report: `31b7682ccc9735450406105227c7d5b9e755aea3057e1c486c96cbc316145ca2`
- Stage-2 verifier: `8b0be684c980769e76b08be2d47bee855faa805394eafe8b977e232e96973358`
- Stage-2 ELF: `9e80c176a092f31dca06fbca89bdcaa60b54907dbeff25434fd29b2f659c5153`
- Stage-3 report: `71e56af574204c4c97445ee43e25b93a68251196e5ce521008f0316ec9d45587`
- Stage-3 verifier: `01c77ecdc1afdb07a78c2866d6f96d39bd2057410815ebee9fe960fddd8b13d5`
- Stage-3 ELF: `c0fbfd9539962711b6612fb9fe55a1cacf7a5dcd8404766d77c9e8bf637a03e1`
- Candidate source: `291ea15d84617ef768148119c727c2d3caeb136c2930546d3c7ffb088876fdd8`
- Inventory builder: `8a01e3a0298824d6d8d088a72527f94c186c4c52c05b49504c45b2b222178ea1`
- Candidate PPC object: `a84e12eac49d09629f4bc286ddc8285b35471956139d3e50b9ba6d750815ac95`
- Original-source aggregate object: `048669d19b30968a978844b403c4f293971611601990c531d04792f4465826fe`
- Full progress JSON / Markdown: `1209a87d98410008a5feb8ddf78257855cab62e6e1cd62d1cb003b3b81ee616b` / `0e01d763876624c2a7de6916fe723bba8b05bd2523eea9dff23f4c2379472342`
- Reconciled progress JSON / Markdown: `5f73c729f70efc867e6c3e94bbe0d6ca1b7999de439099c8e91a53580aefab4b` / `d215dba2a94be9091c07261c69e818a978036c5d0c06c81c1c90290f0faaddcb`
- Baseline manifest unchanged: `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154`

Changed paths include `research/app_process_candidates.cpp`, the two stage-2/3 verifiers, `tools/build_full_game_inventory.py`, refreshed research reports/ELFs and original build outputs, refreshed progress reports, `WORKSPACE_STATUS.txt`, `NEXT_STEPS.txt`, and this checkpoint. `BASELINE_MANIFEST.json` remains untouched.

## Next work

Continue state-5 frontend stages 4 and beyond, inspect where these loads lead into match initialization/gameplay, then resume broad recovery across other original-game subsystems. Do not infer parent-function completion from these path-level results.
