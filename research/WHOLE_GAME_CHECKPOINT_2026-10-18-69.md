# Whole-game decompilation checkpoint — CEnvironment renderer constants and dispatch

## New evidence

Refined `research/c_environment_render_map.md` from the complete assembly dispatch. Corrected the status routing: 1–4/6/9 general transform path; 5/7/11 event geometry replacement and common object submission; 8/10 counted subobject group A; 13 counted group B; 0/12/14+ skip submission, with status 6's separate shadow call.

Decoded the DOL-backed event geometry strings and gates:

- mode byte 11 + event byte 7: `PS04` / `PP04`
- mode byte 9 + event byte 9: `PH03` / `PHT3`
- mode byte 5 + event byte 6: `PH00` / `PP00`

The first or second name is selected by a nonzero/zero word at `g_pGameGlob + selector*0xB400 + 0x8CC8`, with selector from object byte `+0x1BA5`. Identified `0x800FB660` as a 360-entry float sine table sampled in degree steps. These details are recovered from DOL bytes and assembly, but do not yet constitute a reconstructed function or verified code coverage.

## Coverage and validation

No candidate implementation was added. No differential test, build, or reconciliation was run. Counts remain at the previous verified checkpoint: 2,379 routines; 1,356 verified; 269,700 total verified code bytes; 249,284 / 771,668 game-specific bytes (32.3046%); 668 game assembly fallbacks; 355 SDK/runtime routines. Whole-game recovery remains active and incomplete.

DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`. Baseline manifest and original build were not changed.

## Next

Implement and differentially verify `RenderObjects__12CEnvironment`, starting with the ordinary transform paths and then event geometry and subobject paths. Confirm field formulas and selector semantics; keep static map and untested source separate from verified coverage. Then continue `func_80031FBC` and broader whole-game paths. `NEXT_STEPS.txt` is updated.
