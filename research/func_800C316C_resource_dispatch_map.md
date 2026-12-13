# `func_800C316C` resource dispatcher map

This is an assembly-derived working map of the 3,448-byte routine at `0x800C316C`, not a C reconstruction or verification claim. Labels and call sites come from `asm/text_0x800a3b3c.s`; roles called out below are marked as confirmed only when supported by the existing recovered C helpers or direct instructions. The DOL remains the behavioral authority.

## Entry and resource-slot acquisition

- Inputs: `r3` is retained as a base object; `r4` selects a `0xF4`-byte entry under the pointer at `[r3+0x38]`; `r5` is retained as an image/resource pointer. This is directly visible in the entry instructions.
- `0x80259730` is the global enable gate. A zero value returns `-1` before slot acquisition.
- The registry is the 64-entry table at `0x8020741C`, stride `0x64`. The entry scan reserves the first slot whose `+0x5C` field is zero. If none is available, `func_800C4FBC` performs allocator/release fallback; `-1` propagates as failure.
- The chosen slot is then populated from the selected `0xF4` resource entry. This dispatcher writes registry fields including `+0x50`, `+0x2C`, `+0x38`, `+0x3C`, `+0x48`, `+0x54` and `+0x60` before selecting format-specific work.

## Resource and renderer branches

- `0xC33C8` tests the entry resource pointer at `+4`. The nonzero path performs resource/dimension calculations and the zero path uses the alternate `func_800C45F0` path.
- Three `func_800C4790` call sites build renderer image state for descriptor offsets `+0x14`, `+0x84`, and another branch-specific descriptor. `func_800C4790` now executes as C in its differential suite, composed with its lookup, slot allocator/release and renderer helpers.
- Five `func_800C52F8` calls select renderer resource classes. Existing static analysis shows the three texture-bearing sites use classes 20/25 and two no-texture sites use classes 1/15; the full dispatcher remains unverified.
- Six `func_800C4B64` calls initialize renderer records. The dispatcher also calls `func_800C5A54` for renderer transforms and uses `func_800C6274` for resource-derived sizing.
- Error branches at `0xC38E0`/`0xC3C4C` release renderer records through `func_800C5480`; successful completion reaches `func_800C3E3C`, marks registry state, updates resource-to-handle lookup at `0x80208E1C`, and returns the chosen handle.

## Direct-call inventory

| Callee | Calls | DOL call sites |
|---|---:|---|
| `func_800C0460` | 7 | `0x800C31DC`, `0x800C3324`, `0x800C3338`, `0x800C334C`, `0x800C3360`, `0x800C337C`, `0x800C34A8` |
| `func_800C4B64` | 6 | `0x800C3640`, `0x800C3738`, `0x800C39F8`, `0x800C3BD0`, `0x800C3C10`, `0x800C3CBC` |
| `func_800C52F8` | 5 | `0x800C3614`, `0x800C3704`, `0x800C39CC`, `0x800C3B90`, `0x800C3C9C` |
| `memset` | 5 | `0x800C37AC`, `0x800C3A60`, `0x800C3A74`, `0x800C3D5C`, `0x800C3D70` |
| `func_800C5A54` | 4 | `0x800C3664`, `0x800C3754`, `0x800C3BF4`, `0x800C3CE0` |
| `func_800C03A8` | 3 | `0x800C31BC`, `0x800C3284`, `0x800C3EC4` |
| `func_800C4790` | 3 | `0x800C3544`, `0x800C36B4`, `0x800C38C0` |
| `func_800C6274` | 2 | `0x800C3490`, `0x800C37E4` |
| `func_8008254C` | 2 | `0x800C37FC`, `0x800C38DC` |
| `func_800C5480` | 2 | `0x800C38EC`, `0x800C3C58` |
| `func_800C45F0` | 2 | `0x800C3A90`, `0x800C3C40` |
| `func_800C4414` | 2 | `0x800C3D88`, `0x800C3DF8` |
| `func_800C4F84` | 2 | `0x800C3DD0`, `0x800C3E38` |
| `func_800C4FBC` | 1 | `0x800C3244` |
| `func_800C43D4` | 1 | `0x800C3294` |
| `func_800C5108` | 1 | `0x800C32A4` |
| `func_800C6C00` | 1 | `0x800C38FC` |
| `func_800C4C70` | 1 | `0x800C3E50` |

## Remaining work

1. Recover each format branch into readable C and bind the descriptor/renderer record structures instead of retaining register-derived offsets.
2. Compose actual candidate C implementations at the shared helper call sites while running realistic descriptors through the original caller `func_800BD8D0`.
3. Differentially compare return handles, allocation/release calls, full registry/renderer state, image/resource bytes, stack and ABI state for both success and failure paths.
4. Keep unimplemented format branches assembly-backed until recovered; do not credit this map as source or verified bytes.

Current whole-game baseline at mapping time: 1,468/2,385 routines verified; 268,796/771,668 game-specific code bytes (34.8331%).

## Input identity

- DOL: `GTJE5L` rev 0; SHA-1 `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`; SHA-256 `93067230ad68901dd41f56752dc431d6c6904f75cd85d754eeea619f982adc14`.
- Assembly listing: `asm/text_0x800a3b3c.s`; SHA-256 `60338e43c0be784f31f04720a43a7d4a17d17d1da8ac70238d48aa4ee15e7d94`.
