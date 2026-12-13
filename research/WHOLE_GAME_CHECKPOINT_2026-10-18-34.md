# Whole-game decompilation checkpoint - 2026-10-18 APP_Process state-5 stage 10

## Arena OSD loading and special-event initialization

Added `APP_ProcessState5Stage10__Fv` and its path wrapper in `research/app_process_candidates.cpp`. The DOL branch formats `GFX\\OSD\\%s` from the arena-name table at `0x800FCBC4 + frontend[0x5BD] * 14`, loads it into `game + 0x240`, calls the special-event factory with the arena byte, and stores the returned pointer at `game + 0x2D880`. If the factory returns a non-null object, arena 1 calls `func_8006C2DC(event)`, then the code reads the vtable adjustment at `+0x10` and initializer at `+0x14` and calls it with `event + adjustment`. The common tail advances stage 10 to 11.

The stage-10 differential verifier passes 52 cases: arena IDs 0-12, null/non-null factory returns, two frame masks, and three signed vtable adjustments. It executes the original DOL `sprintf` in both runs and compares the formatted resource path, ordered helper/factory/virtual call traces, stored event pointer, frontend/game/state memory and stack boundary. Factory, arena helper, and virtual initializer internals are represented by explicit fixture doubles and remain outside this path-level claim.

All 25 APP_Process path verifiers pass after the source change. The inventory records 25 path slices and does not award this path whole-function or byte-coverage credit. The refreshed 109-module original-source build succeeded and reconciliation passed; the aggregate remains a relocatable object, not a matching DOL. Whole-function inventory remains 1,342 / 2,375 routines verified, 242,820 / 771,668 game-specific code bytes (31.47%), 673 assembly fallbacks / 496,724 bytes, 355 SDK/runtime routines / 172,972 bytes, and five unverified reconstructed entries / 164 bytes. Full-game recovery remains incomplete.

Evidence hashes:

- DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`; file SHA-256: `93067230ad68901dd41f56752dc431d6c6904f75cd85d754eeea619f982adc14`
- Stage-10 report: `6880809db7870163020f3337f31052aa194a031e02e6f7063a2fccecb8c75186`
- Stage-10 verifier: `43e27f1c0c277878e9bcd8fc9744bb631f8379c5e9a5e86e1f65eb58220024de`
- Stage-10 verification ELF: `b97d26e04b0d0ff8172bbef2bc78cd02813c11ca0b1e0e418fa4b9a309620d1b`
- Candidate source: `24411a8422b23da7a3700221316f40ff151145de58a5f739b8860838c4c6d445`
- Inventory builder: `22b580445a8a8ea0bbd220a6892c44d4eee9d5f813687647db542e55013518bd`
- Candidate PPC object: `5b9b9ed943d3d9e094dc28548768c96f89479d0def0c2101d32ebf519087e256`
- Original-source aggregate object: `b4f6e04d112f9ef98542a526dbf192a830901dee68272862b4ef7c1a957d2938`
- Full progress JSON / Markdown: `f6be1f8c1e36075d2e2f8d60cae299a6ffc2ad06086b72b1f89be221d96e2ccc` / `31cab321acdf04b6bf6b0ad0b4eaabe01c213aae11d3345c198f5ced7daaf248`
- Reconciled progress JSON / Markdown: `5f73c729f70efc867e6c3e94bbe0d6ca1b7999de439099c8e91a53580aefab4b` / `d215dba2a94be9091c07261c69e818a978036c5d0c06c81c1c90290f0faaddcb`
- Baseline manifest unchanged: `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154`

Changed paths include the candidate source, stage-10 verifier, inventory builder, refreshed path reports/ELFs and original build outputs, refreshed progress artifacts, `WORKSPACE_STATUS.txt`, `NEXT_STEPS.txt`, and this checkpoint. `BASELINE_MANIFEST.json` remains unchanged.

## Next work

Continue state-5 stage 11 and later event setup, inspect the transition into match initialization and gameplay, then continue broader source recovery across the original executable.
