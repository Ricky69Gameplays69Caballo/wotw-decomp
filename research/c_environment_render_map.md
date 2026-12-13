# CEnvironment object renderer map

Target: `RenderObjects__12CEnvironment`, DOL `0x80033568..0x800340A7` (2,880 bytes), assembly in `asm/text_0x8001009c.s`. The bounded C path candidate covers ordinary statuses 1, 2, 3, 4, 6, 7, 9, and 11 plus status 5's event-geometry path at each possible slot position. The 450-case hash-bound DOL report is `build/research/environment-render-paths-verification.json`; it includes four mode/event pairs, both name-selector outcomes, nonmatching pairs, and status-5 alternate geometry. Status-6 shadow coverage is only its `+0xC8 == 0` early return. This remains path-only evidence, not whole-function recovery or function coverage. Counted statuses 8, 10, and 13 and complete shadow rendering remain open.

## Outer loop and shared context

- Iterates exactly 50 object slots (`r26 = 0..49`), with slot address `env + 0x22AC + slot * 0x1BB0`.
- Status byte: object `+0x1BA4`. Statuses 1–4, 6, 7, 9, and 11 use the general transform path; status 5 alone runs event geometry selection then common object submission; 8 and 10 render counted subobject group A; 13 renders group B. Statuses 0, 12, and 14+ skip submission (status 6 still gets its shadow pass).
- Render context/list is `env + 0x20E8`; geometry bank pointer is `env + 0x20F0`.
- Sets current lighting environment from `*(g_pGameGlob + 0x2D87C) + 0x212C` before iteration; resets it to null after the loop.
- Object geometry data normally lives at object `+0x7EC`; some branches select the alternate instance at `+0x750`.
- Per-object model scale is geometry record `*(selectedGeometry) + 0x2C`.

## State-specific paths

- Status 5 (dispatch at `0x80033650`): event geometry selection applies to four matching pairs: mode byte `match+0x5BD` and event type byte `event+0x85` of (11,7) -> `PS04`/`PP04`; (9,9) -> `PH03`/`PHT3`; (7,0) -> `PH00`/`PP00`; (5,6) -> `HS04`/`PH04`. Statuses 7 and 11 use the ordinary transform path. `PSR_ReturnGeometryFromID` resolves the chosen string. For a nonzero word at `g_pGameGlob + selector*0xB400 + 0x8CC8` (selector is object byte `+0x1BA5`), choose the first name in the pair; otherwise choose the second. Copy the full 0x9C-byte geometry record from `[env+0x20F0 + id*0x9C]` into object `+0x7EC`. Status 5 selects `+0x7EC` for submission when its event record's word at `+4` is nonzero; otherwise it uses `+0x750`.
- Statuses 1–4, 6, 9 (dispatch at `0x80033A70`): select geometry instance based on substate `+0x1BA7`, status, and event-record word `+4`; set alpha from object byte `+0x1BAC`. Construct a rotation matrix from three floats at object `+0x1B78`, then multiply by the object's matrix at `+0x1018`. Scale matrix components by geometry scale and event animation factors from byte `+0x1BAD`; clamp axes near zero to `1e-6` (`0x800F3874`). Status 2 has a piecewise/table-driven animation curve (table `0x800FB660` is the 360-entry sin-degree table); status 9 applies an additional linear fade. If event record byte `+0x7B` is 6, apply a second table-driven factor to the second matrix axis. Copy the resulting transform fields into the selected geometry record, copy position from object `+0x1B6C`, and submit via `PSR_ClipAndAddObjectToRenderList`. The transformed basis/scale fields are also copied back into object offsets `+0xFD8..+0x1010`.
- Statuses 8 and 10 (dispatch at `0x80033DF0`) iterate count from event-record byte `+0x80`; status 13 (dispatch at `0x80033F20`) iterates byte `+0x81`. Each element has a 0x9C-byte renderer geometry and 12-byte angular/offset data. Alpha comes from object `+0x1BAC`; each subobject gets a rotation derived from environment arrays at `env+0x3CEC` / `+0x3CF4`, model scale from its geometry record, and translation from object `+0x19B0/+0x19B4/+0x19B8`. Submit each generated instance. Status 13 uses geometry at object `+0x888 + i*0x9C`; status 8/10 use object `+i*0x9C`.
- Every state-6 object invokes `MISC_RenderShadow(object+0x1058, 0xFF)` after its regular/skip path.

## Calls and verification boundary

Calls include `PSR_SetCurrentLightingEnv`, `PSR_ReturnGeometryFromID`, `PSR_SetObjectAlpha`, `SetRotation__10CRotMatrixG5Vec3Ff`, `MATHS_SetPSRMtxFromCRotMtx`, `MATHS_PS2_SFX_MulMatrix`, `PSR_ClipAndAddObjectToRenderList`, `MISC_RenderShadow`, and `memset`. A differential verifier must preserve observable call order/arguments and all object/geometry mutations. Any capture stubs for renderer services need to be identical on original and candidate; the math routines must either run from the pristine DOL or have their output mutations modeled and independently checked.

## Next implementation steps

1. Clarify the per-player `+0x8CC8` selector's semantic name through player layout/callers; its address use and selected outcomes are covered by fixtures.
2. Cover counted subobject statuses 8/10/13, their count and angle arrays, and mixed-slot interactions.
3. Exercise full shadow rendering with realistic shadow fixtures and broaden event-path fixtures using real arena state.
4. Keep this renderer candidate path-only until every branch, memory effect, call argument/order, and stack effect in the 2,880-byte parent is covered.

