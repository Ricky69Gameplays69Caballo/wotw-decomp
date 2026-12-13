# Illustrated level cards

Implemented 2026-10-13 from the user's kitchen and beach menu references. The
PC selector now has a wide illustrated strip, original large English title,
B BACK and A SELECT prompts, narrow letterbox bands and the requested blue
`BG1.gmf` backdrop. All thirteen cards render. Default unlocks still expose only
the arenas permitted by the recovered save and packed-roster rules.

## Recovery

`GFX/FE/LEVEL.gmf` is a 3,733,952-byte GMF2 geometry container. Its original
reader is `func_800B2958`; `tools/trace_gmf.py` executes that reader against the
verified DOL with bounded file and allocator callbacks. Cache maintenance and
GX object setup are intercepted. Geometry parsing, relocation and palette
conversion execute as original instructions. The geometry path requires a
second startup scratch array at `0x801886AC`; the existing texture path already
used the first at `0x801886A8`. The geometry trace has a bounded two-million
instruction budget, while other harness calls retain their previous default.

`tools/export_level_art.py` follows relocated 0x9C-byte geometry records,
0x34-byte primitive-group records and 0x18-byte primitive records. It resolves
material texture pointers through captured GX objects. The card display lists
use GX triangle strips/lists with separate eight-bit position/UV indices.
Position arrays are three signed 16-bit components; UV arrays are either two
unsigned bytes with eight fractional bits or two signed shorts with eleven.
The export preserves recovered uniform layer scales. Settled X/Y translations
are zeroed by the original reset at `0x80012C74..0x80012CDC`.

The result covers **58 meshes, 73 referenced textures and 200 nondegenerate
triangles**. It includes all `bk`, `md`, `fg`, `tt` layers in the original order:
KT, HH, SC, SH, CB, BQ, BH, SK, LB, WT, BX, MK, HL. These yield the original
illustrations and English titles, including A FRIDGE TOO FAR and PAWS.

The C8 artwork has two colour-component palette arrays. The reader byte-swaps
each pair at `0x800B3C08/14`, initializes two IA8 GX objects, and the rendering
path combines their intensity/alpha components into colour. Native decoding
uses the original file's RG and BA arrays directly. WLA1 palette marker 3 means
this pair representation; it is not a GX TLUT enum. Standard texture-only GMF2
loading retains its previous format restrictions and geometry rejection.

The shared sky atlas has three settled vertical offsets, 0, .25 and .5. These
are exported from `SetSky`'s arena type table at `0x80173790` and row table at
`0x8017379C`, including the original half-delta UV adjustment. This gives PAWS
its daylight sky and HAUNTED MOUSE its night sky.

## Export and native composition

`prepare_pc_assets.py` generates ignored `GFX/FE/level_art.bin`. The WLA1 file
contains big-endian fields:

| Offset | Content |
| --- | --- |
| 0 | WLA1 magic |
| 4 | Export byte count |
| 8 | Original LEVEL.gmf byte count |
| 12 | CRC32 of the complete original container |
| 16 | Texture count |
| 20 | Mesh count |
| 24 | Thirteen float sky offsets |
| 76 | Forty-byte texture records: dimensions, format, mipmap flag, data/palette offsets, palette count/representation, S/T wrap modes |
| After textures | Four-byte mesh label, triangle count, then texture index and twelve floats per triangle (x,y,u,v for each vertex) |

`port/level_art.cpp` validates lengths, dimensions, texture/palette bounds,
indices, finite bounded vertices, unique mesh names, required layers and the
source container CRC. It decodes textures using native C++, rasterizes clipped
triangles with bilinear sampling, texture wrapping and source-over blending,
and caches the current card. No PowerPC execution, DOL access or emulator is
required at runtime. Pixel decoding uses each texture's base mip level.

The PC view uses a 1280x656 canvas and an illustrated band at y=146..507.
The projection width/height, clipping, upper highlight and footer fitting are
PC composition choices fitted to the supplied reference. Recovered background
layer scaling of 1.08 is retained, while title meshes retain their own scales.
This is not a matching reconstruction of the original camera/render list or
animated carousel. English uses the baked title mesh; the other five languages
use recovered localized text over the same illustrated layers.

Arrows cycle unlocked arenas; Enter/A selects and B/Backspace restores the
player screen. The selected index now survives Back and Start. Destination 22
still shows the pending-match dialog; loading and fighting remain unfinished.

## Verification

`tools/verify_level_art.py` checks fresh original-loader export identity and
compares all **1,802,560 native decoded pixels** against the pinned, unchanged
Dolphin decoder. Paired palettes are compared with the original reader's final
memory bytes and independently decoded as two IA8 TLUTs before reconstructing
RGBA. The test oracle protocol's optional palette selector does not change its
upstream decoder source or the preceding suites' default RGB5A3 requests.

The suite renders thirteen distinct cards and rejects fifteen malformed asset
fixtures plus three invalid card indices. It checks current source, asset and
native executable hashes. The separate Quick screen suite checks Kitchen/Beach
cycling, retained arena state, roster restoration, six-language captions and
actual Win32 input. Its 24 forced repaints/resizes preserve pixels and GDI counts.

Ignored evidence:

- `build/pc/level-art-verification.json`
- `build/research/level-card-00.png` through `level-card-12.png`
- `build/research/quick-game-blue.png.levels.png`
- `build/research/quick-game-blue.png.beach.png`
- `build/research/illustrated-level-full-run.log`

The combined status now requires the level-art suite. Continue with destination
22 loading, native general geometry/material parsing, original camera and
carousel transitions, followed by character animation and match simulation.

The complete runner passed on 2026-10-13 with executable SHA-256
`48beabbbbe80bc84e512783ade7261fb275cf2ddece9d98582fc6942b337b517`.
`build/research/summary.json` includes current `native_level_art`,
`native_level_selection` and `native_quick_screen` evidence. The integrated
window suite passed all 24 repaint/resize checks with stable GDI resources.

Verified loading targets for the next iteration:

| Original routine | Address | Role |
| --- | --- | --- |
| LoadLoadingScreenData__9CFrontEnd | 0x80015800 | Builds `GFX\\FE\\LOAD_` + language + `R.RAW`/`B.RAW`, then loads frontend background slot 5 |
| LoadAndInitialise__12CEnvironmentUc | 0x8002F694 | Arena environment loading and initialization |
| LoadObjectRenderInfo__12CEnvironmentUcPUcUc | 0x80030380 | Environment object render data |
| LoadCharacterFromMemory__FP24CHARACTERSET_INFORMATIONPv | 0x8003EAC4 | Character-set decoding entry |
| PLYR_Loading_ReadCharacterSetFromFile__FPcP24CHARACTERSET_INFORMATION | 0x8003EAFC | Character-set file loading entry |

These addresses and filename literals were inspected in the verified DOL and
assembly; those routines have not been ported or counted as verified behavior.
