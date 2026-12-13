# Whole-game decompilation checkpoint - 2026-10-18 APP_Process state-5 stages 8 and 9

## Arena resource selection and stage-9 resource load

Added `APP_ProcessState5Stage8__Fv` and `APP_ProcessState5Stage9__Fv` with full path wrappers in `research/app_process_candidates.cpp`.

- Stage 8 calls `func_80079644`, selects the arena name at `0x800FCB0E + frontend[0x5BD] * 14`, formats it with `GFX\\SFX\\%s`, loads the result into `game + 0x1E0`, and advances the stage to 9.
- Stage 9 calls `func_8000C440(game + 0x210, 0x800F0F3C)` and advances the stage to 10.

The stage-8 verifier passes 28 DOL differential cases covering all 14 arena-name entries and two frame masks. It compares helper order, exact formatted paths, loader arguments, relevant memory/state and stack boundary. It executes the original DOL's `sprintf` in both runs and stubs the preliminary helper and resource loader. Stage 9 passes 18 DOL differential cases comparing call arguments, state/memory and stack boundary. All 24 APP_Process path verifiers were rerun against the final candidate source and passed.

The inventory now records 24 APP_Process path slices; these are not whole-function claims and receive no whole-function or byte-coverage credit. The refreshed 109-module original-source build succeeded and reconciliation passed, but the aggregate remains a relocatable object rather than a matching DOL. Whole-function inventory remains 1,342 / 2,375 routines verified, 242,820 / 771,668 game-specific code bytes (31.47%), 673 assembly fallbacks / 496,724 bytes, 355 SDK/runtime routines / 172,972 bytes, and five unverified reconstructed entries / 164 bytes. The whole-game objective is unfinished.

Evidence hashes:

- DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`; file SHA-256: `93067230ad68901dd41f56752dc431d6c6904f75cd85d754eeea619f982adc14`
- Stage-8 report / verifier / ELF: `e6ea88f6863a98ee2e6a172cac56cd61b32f7fc94b714632d8ececa4d3e6ffeb` / `4fd5ce2207b4c3022c0b01ee848cbb6ea8937dc5776bdb50b1f2d5bb28cd3c3f` / `b981dc76a0daff6865854b6263ccb74c8ded6f974309f9eeaf778bff1999ff06`
- Stage-9 report / verifier / ELF: `695737ca1e2beadec689f1e5ef5ce05dc29e20ce9ca33e89cbe1eee4fab6184e` / `191c389543fc5e0ce10749e94c177d10cb5980f92292e35757f5eb7899fdff60` / `086396778b80141a815734719e0c55105ee2665d8db24a03a40bb7fd8e22c342`
- Candidate source: `2c09330219cb00aa5b3e979948e4fb5a776fba1372cbe02cdb1d97602de7a8dc`
- Inventory builder: `20077fcc9c1504f1e6765dfcff34ebe2fcb752c64a641f33b96f6ef41064edf8`
- Candidate PPC object: `595c0fc4b1ce186f46cb96d2ddfef632b618eb67727379652d672e56eaf113de`
- Original-source aggregate object: `88e69cf3787f32833183cf4d8321b58052a29a3f47a67f87782b55cc1011903a`
- Full progress JSON / Markdown: `fb593ef18260483cdad4ad54340c9b0e7f32963bcdc590bd5deab5900178ad3d` / `7b6427f0c8d8a325c39daa0fba34adcf53b6f4fcf98ea989d756557c9dec7e39`
- Reconciled progress JSON / Markdown: `5f73c729f70efc867e6c3e94bbe0d6ca1b7999de439099c8e91a53580aefab4b` / `d215dba2a94be9091c07261c69e818a978036c5d0c06c81c1c90290f0faaddcb`
- Baseline manifest unchanged: `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154`

Changed paths include the candidate source, stage-8/9 verifiers, inventory builder, refreshed APP_Process reports/ELFs and original-build output, refreshed progress artifacts, `WORKSPACE_STATUS.txt`, `NEXT_STEPS.txt`, and this checkpoint. `BASELINE_MANIFEST.json` remains unchanged.

## Next work

Recover stage 10's formatted arena-resource load and special-event construction/virtual initialization path, then trace later frontend stages into match initialization and gameplay. Continue broad C/C++ recovery across the original executable.

