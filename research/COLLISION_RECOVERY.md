# GTJE5L rev 0 — Collision / Vector Math Recovery Notebook

Every statement here was derived from `research/collision_candidates.cpp`,
`research/collision_layout.h` and `build/research/collision-verification.json`.
If this notebook disagrees with those files, the source and report win.

## 1. Status

- **RECONSTRUCTED / BEHAVIORALLY VERIFIED** for all functions listed below.
  - The original instructions in `baserom.dol` (SHA-1 `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`) are the reference.
  - The candidate is compiled with Zig 0.15.2 (`powerpc-freestanding-none -O2 -ffp-contract=off`) and linked with `ld.lld`.
  - Both run under Unicorn 2.1.4. Results are compared bit-exactly: GPR/FPR returns, output buffers, struct fields and scratch guard bytes.
  - Latest focused collision/spline result: **4,854 calls across 61 functions, 0 mismatches**.
- **NOT INSTRUCTION MATCHED.** The original toolchain (ProDG `ngccc` / Metrowerks) is not available, so no byte comparison was done.
- **Coverage breakdown:**
  - Leaf vector math & collision primitives: 100–800 cases each.
  - Surface type / force functions: 40 cases across players and surface types.
  - Environment & player sweep callers: hand-built cases targeting all branch arms (regular, linked player 0xC7, object target, flamer owner filtering, slide recursion, and shadow raycasting).
- **External calls:**
  - `sqrt`, `memset` and `memcpy` resolve to the DOL's own routines through `research/collision.ld`.
  - `CEventManager::PostEvent` (event `0x200`) is run against a fake event-manager pointer.

## 2. Address map

| Address | Symbol | Recovered signature (research names) |
|---|---|---|
| `0x800037C0` | `MATHS_VectorMagnitude__FP5Vec3F` | `f32 (Vec3F*)` = `sqrt(y*y + x*x + z*z)` (fmadds order y→x→z) |
| `0x800037F8` | `MATHS_VectorNormalise__FP5Vec3F` | `void (Vec3F*)`; divides only if `mag != 0` |
| `0x80003858` | `func_80003858` | `f32 (Vec3F*)`; normalise, returns `mag`, or `0.0f` and leaves vector untouched if `mag == 0` |
| `0x800038C0` | `MATHS_VectorCrossProduct__FP5Vec3FN20` | `void (out, a, b)`; reloads inputs per component |
| `0x80004404` | `MATHS_DistanceBetweenTwoPoints__FP5Vec3FT0` | `f32 (a, b)` = `|a-b|` |
| `0x8000445C` | `func_8000445C` | `f32 (a, b)` = squared distance `|a-b|²` (no sqrt) |
| `0x80004D18` | `COL_RegisterMallocFunc__FPFUiUi_Pv` | stores to SDA `gs_pCOL_MallocFUNC` |
| `0x80004D24` | `COL_GetClosestPointOnLine__FP5Vec3FN30` | `f32 (a, b, p, out)`; clamps `t=dot(p-a,b-a)/|b-a|²` to [0,1], returns squared distance `|p-out|²` |
| `0x80004E78` | `COL_ClosestPointOnTriangle__FP7COL_TRIP5Vec3FT1` | `s32 (tri, p, out)`; edges v0v1, v1v2, v2v0; returns winning edge index |
| `0x80004F70` | `COL_PointIn2DTriangle__FP5Vec2FT0` | `u32 (p, tri2D[3])`; crossing-number (ray toward +x) parity using edge table `lbl_800FC1A8[3][2]` |
| `0x80005094` | `COL_PointInTriangle__FP7COL_TRIP5Vec3F` | `u32 (tri, p)`; drops dominant `|normal|` axis (x→(y,z), y→(x,z), else (x,y)) |
| `0x800051EC` | `COL_GetRaySphereIntersection__FP10COL_SPHEREP5Vec3FN21Pf` | `u32 (sphere, origin, dir, outPt, outT)`; thresholds `0.001f`; `t = proj - sqrt(disc)` |
| `0x80005328` | `COL_GetRayPlaneIntersection__FP9PLANE_EQNP5Vec3FN21` | `u32 (plane, origin, dir, outPt)`; rejects `|n·dir| < 0.001f`; no `t>0` check |
| `0x80005390` | `func_80005390` | internal label inside `0x80005328`, not a separate function |
| `0x800053F8` | `COL_DoSphereSphereSweepTest__FP10COL_SPHEREP5Vec3FT0T1` | `u32 (sA, velA, sB, velB)`; overlapping → zero both vels, return 1; hit → scale vels by `t∈[0,1]` |
| `0x80005704` | `COL_DoSpherePlaneCollision__FP10COL_SPHEREP5Vec3FP16COLTRIANGLE_LISTT1PUcbT5Pb` | `s32 (sphere, vel, list, outSlideVel, outListIdx, checkGround, applySlide, outGroundFlag)`; returns hit triangle index or `-1` |
| `0x80006124` | `COL_DoesSphereIntersectPlane__FP10COL_SPHEREP7COL_TRI` | `u32 (sphere, tri)`; `|plane dist| <= r` and closest-edge-point dist² `< r²` |
| `0x80079828` | `MISC_GetRayPlaneIntersection__FP9PLANE_EQNP5Vec3FN21Pf` | as `COL_GetRayPlaneIntersection` but also writes `*outT` |
| `0x80079900` | `MISC_GetShadowGroundPoint__FP16COLTRIANGLE_LISTP5Vec3FN21Pf` | `u32 (list, origin, outPt, outNormal, outDist)`; ray `(0,-1,0)`, nearest `t>0` hit inside triangle |
| `0x8002C1A0` | `func_8002C1A0` | `void (CEnvironment*)`; rebuilds `colTriList`: entry 0 = static tris, then one entry per active object (`state==3`, `colGroupIndex != -1`) of 50 |
| `0x8002C234` | `IsSphereInCrusha__12CEnvironmentP10COL_SPHERE` | `u32`; only when `matchState->arenaId == 2`; AABB `x∈[0,45]`, `z∈[80,145]`, `y-r <= 23` |
| `0x8002C2D0` | `DoPreThrowCollisionCheck__12CEnvironmentP5Vec3FT1f` | `u32 (env, origin, dir, maxDist)`; static list entry 0 only; on hit `origin -= dir * ((maxDist - bestT) + 0.5f)` |
| `0x8002C414` | `ENV_DoLandscapeCollisions__12CEnvironmentP10COL_SPHEREP5Vec3FbT3UcPUiPUcT2T3` | `u32 (env, sphere, vel, doSlide, allowRecurse, depth, outFlags, outSurface, outNormal, checkGround)`; recursion while `depth <= 4` |
| `0x80030578` | `ConstructObjectColTri__12CEnvironmentP6OBJECTP5Vec3FT2` | `void (env, obj, pos, unusedVec)`; copies group tris, translates by `pos + groupOffsetA[g]`, recomputes `plane = (normal, -normal·v0)` |
| `0x8002C69C` | `DoPlayerPlayerCollisionTest__FP10COL_SPHEREP5Vec3FT0Uc` | `u32 (sphereA, velA, otherPlayerSphere, extraTargetId)`; sweep tests against otherPlayerSphere and optional extra sphere (0x63 = none, 0xC7 = linked player from `g_pGameGlob + idx*0xB400 + 0x8CD8`, else `env->objects[extraTargetId]` if `playerCollide==1`) |
| `0x8002C854` | `ENV_DoLandscapeCollisionsWithPlayerPlayerTest__12CEnvironmentP10COL_SPHEREP5Vec3FbT3UcPUiPUcT2T3T1UcT3` | `s32 (env, sphere, vel, doSlide, allowRecurse, depth, outFlags, outSurface, outNormal, checkGround, otherPlayerSphere, extraTargetId, skipPlayerTest)`; landscape sweep collision with optional player-player sweep test on slide velocity |
| `0x8002EBF4` | `DoPlayerFlamerCollision__8CHazardsP10COL_SPHEREP5Vec3F` | `u32 (hazards, sphere, vel)`; tests `sphere` against active sub-spheres of all active hazards (skips hazard `i` for player `i+1`), returns `0x100` (type 1), `0x200` (type 4), `0x40` (other), or `0` |
| `0x80031410` | `ProjectileObjectHitsOtherObject__12CEnvironmentUc` | `u32 (env, projObjIdx)`; sweep tests projectile sphere against all other active objects in `env->objects` (skips `unk1BA7 == 2 || 3`), returns hit object index or `0x63` |
| `0x800340F0` | `ENV_SetPlayersCurrentSurfaceType__FUcUc` | `void (playerIdx, surfaceType)`; writes to global `lbl_801A5C28[playerIdx]` |
| `0x80034100` | `ENV_GetCurrentSurfaceType__FUc` | `u8 (playerIdx)`; reads from global `lbl_801A5C28[playerIdx]` |
| `0x80034110` | `ENV_GetCurrentSurfaceForce__FP5Vec3FUc` | `void (outForce, playerIdx)`; copies global vector `lbl_801A5C2C` to `*outForce` |
| `0x80079674` | `MISC_InitialiseShadow__FP13SIMPLE_SHADOWUcfff` | `void (shadow, type, size, scaleA, scaleB)`; resolves one of six shadow geometry names, copies its 0x9C-byte template, and initializes scale/opacity fields |
| `0x80079B08` | `MISC_CalculateSimpleShadow__FP5Vec3FP13SIMPLE_SHADOW` | `void (origin, shadow)`; calls `MISC_GetShadowGroundPoint` using `g_pGameGlob->pEnvironment->colTriList`, writes hit point, normal, distance, and `hasGround` flag to `shadow` |
| `0x80079B5C` | `MISC_RenderShadow__FP13SIMPLE_SHADOW` | `void (shadow, alphaStep, opacity)`; fades alpha upward, scales the shadow with signed ground distance, aligns its matrix to the ground normal, offsets it from the hit point and submits it to the projected render list. Tests cover the early-out and simple geometry-entry update; the special material-record walk still needs a fixture. |
| `0x80079E4C` | `func_80079E4C` | Initializes spline path storage from a path record, invokes `func_8007A04C`, derives per-segment tangents/control offsets, and sets the ready flag. Six path sizes (3, 4, 5, 8, 16 and 32 points) match the original on the compared data ranges. The substantial coefficient solver `func_8007A04C` remains original assembly. |
| `0x8007A04C` | `func_8007A04C` | Builds natural cubic-spline coefficients independently for x/y/z: second-difference right-hand sides, forward elimination over the tridiagonal system, then back-substitution into the per-point solution array at `spline+0x5A4`. Direct checks and initializer checks pass for 3-, 4-, 5-, 8-, 16- and 32-point paths. Two-point input is excluded because the original reads an uninitialized stack slot in its degenerate back-substitution path. |
| `0x8007A30C` | `func_8007A30C` | `void (spline, segment, outIndex, outPoint, outDirection)`; returns early unless initialized and the segment is in `[0, pointCount-2]`, copies the indexed path point/control vector, then normalizes the direction. Five valid/invalid state cases match the original. |
| `0x8007A5A8` | `func_8007A5A8` | Advances a spline parameter toward a target arc length. It estimates local speed from the cubic derivative, chooses a step from `distance * 0.1 / speed` capped at `0.01`, then accumulates segment length with trapezoidal integration using 0.5 weighting until the target is reached or the final point is clamped. The floating return matches 24 cases spanning path counts 3, 4, 5, 8, 16 and 32. |
| `0x8007A3D8` | `func_8007A3D8` | Evaluates spline position and normalized tangent at an arc-length-adjusted parameter. It calls `func_8007A5A8`, splits the returned parameter into segment/local `t`, evaluates nested Horner form using point/control/coefficient/derivative arrays, and normalizes the output tangent. Twenty-four valid path/distance cases and eighteen early-return cases match the DOL. |

## 3. Layouts (`research/collision_layout.h`, static-asserted)

- **`PLANE_EQN`** (0x10): `a,b,c,d`. Point distance = `a*x + b*y + c*z + d`.
- **`COL_SPHERE`** (0x14):
  - `0x00 u8 unk0`: low half of the event payload / 1-based player index.
  - `0x01 u8 unk1`.
  - `0x02 u8 unk2`: high half of the event payload.
  - `0x03 u8 unk3`.
  - `0x04 f32 radius`.
  - `0x08 Vec3F center`.
- **`COL_TRI`** (0x44):
  - `0x00 PLANE_EQN plane`.
  - `0x10/0x1C/0x28 Vec3F v0,v1,v2`.
  - `0x34 Vec3F normal`.
  - `0x40 u8 hitFlag`: set to 2 on the best candidate.
  - `0x41 u8 surfaceType`:
    - `1` = event trigger. It is not solid; it posts event `0x200` when `|vel| >= 1`.
    - `3` = special surface (out-flag `0x10`).
  - `0x42 u8 eventId`.
  - `0x43 u8 unk43`.
- **`COLTRIANGLE_LIST_ENTRY`** (0x08): `u32 count; COL_TRI *triangles`.
- **`COLTRIANGLE_LIST`** (0x84): `u8 numLists; pad[3]; entry[16]`.
- **`ResearchHazardInfo`**:
  - `0x78 u8 numSubSpheres`.
- **`ResearchHazard`** (0x1A0 = 416 bytes):
  - `0x000 COL_SPHERE subSpheres[15]`.
  - `0x12C u32 subSphereActive[15]`.
  - `0x188 ResearchHazardInfo *pInfo`.
  - `0x19C u8 active`.
  - `0x19D u8 type`.
- **`ResearchPlayer`**:
  - `0xAFD0 f32 bodyRadius`.
  - `0xB2F4 Vec3F posB2F4`.
  - `0xB382 u8 playerIdxB382`.
- **`ResearchSimpleShadow`** (0xD0 bytes):
  - `0x9C Vec3F groundPoint`.
  - `0xA8 Vec3F groundNormal`.
  - `0xB4 f32 unkB4`.
  - `0xB8 f32 unkB8`.
  - `0xBC f32 groundDist`.
  - `0xC4 f32 unkC4`.
  - `0xC8 u32 hasGround`.
  - `0xCC u8 shadowType`.
- **`CEnvironment` (partial):**
  - `0x0000 ResearchHazard hazards[14]` (base class `CHazards`).
  - `0x16C0 u8 numHazards`.
  - `0x1FF4 u32 allowSlide`.
  - `0x2224 entry* staticTriEntry` (points to `g_pGameGlob+0x2CC`).
  - `0x2228 COLTRIANGLE_LIST colTriList`.
  - `0x22AC OBJECT objects[50]`, stride `0x1BB0`.
- **`OBJECT` (partial):**
  - `0x1128 COL_TRI colTris[36]`.
  - `0x1B60 velocity`, `0x1B6C position`.
  - `0x1B94 info*`.
  - `0x1B9C numColTris`.
  - `0x1BA4 u8 state` (`3` = active).
  - `0x1BA5 u8 ownerPlayerIndex`.
  - `0x1BA6 u8 unk1BA6`.
  - `0x1BA7 u8 unk1BA7` (skip check `(u32)b - 2 <= 1`).
- **`OBJECT_INFO` (partial):**
  - `0x7B u8 playerCollide`.
  - `0x7C u8 playerColRadius`.
  - `0x7E s8 colGroupIndex`.
- **`g_pGameGlob` (partial):**
  - `0x2CC` static tri entry.
  - `0x2D4` numColGroups.
  - `0x2D8 groupOffsetA[15]`.
  - `0x38C groupOffsetB[15]`.
  - `0x440 groupTris[15]`.
  - `0x518 matchState*` (`+0x5BD u8 arenaId`).
  - `0x8CD8 + idx*0xB400`: linked `ResearchPlayer *` pointer for player `idx`.
  - `0x2D87C environment*`.
  - `0x2D884 eventManager*`.

## 4. Reproduce

```powershell
$decompConfig = Get-Content 'tools/local/research-config.json' -Raw | ConvertFrom-Json
$env:ZIG_GLOBAL_CACHE_DIR = Join-Path $PWD 'build/zig-global-cache'
$env:ZIG_LOCAL_CACHE_DIR = Join-Path $PWD 'build/zig-local-cache'
& $decompConfig.python tools/verify_collision.py --zig $decompConfig.zig --ld-lld $decompConfig.ld_lld --dol baserom.dol --report build/research/collision-verification.json
```
