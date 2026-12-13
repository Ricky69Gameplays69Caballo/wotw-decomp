# Native texture decoding and preview

The Windows executable now reads the texture-only GMF2 path and displays real
game artwork without an emulator. It supports 89 textures in 16 extracted
frontend/font containers. This is an asset viewer; game menus, scene rendering,
animation, and fighting are still pending.

## Run and export

From the repository directory, after `tools/run_research.ps1` succeeds:

```powershell
& .\tools\run_pc_preview.ps1 -View Background
& .\tools\run_pc_preview.ps1 -View Fonts
& .\tools\run_pc_preview.ps1 -View Characters
& .\tools\run_pc_preview.ps1 -View MenuArt
```

Left/Right browse textures in the selected container; Esc closes the window.
Each title identifies the asset, texture index, name token when available, and
dimensions. Alpha is composited over a checkerboard in the viewer. PNG exports
preserve the decoded RGBA pixels and transparency. Close viewers before a rebuild.

```powershell
& .\build\pc\wotw_core.exe --texture-info .\game\assets\files 'GFX\FE\FE.PS2'
& .\build\pc\wotw_core.exe --view-texture .\game\assets\files 'GFX\FE\BG1.PS2' 1
& .\build\pc\wotw_core.exe --export-texture .\game\assets\files 'GFX\SFX\FONT.PS2' 1 .\build\pc\FONT.png
```

The first shared texture may be a small utility texture, so index 1 is the
default for direct viewing. The character launcher starts at index 3 in FE.gmf.
Generated PNGs and extracted assets are ignored by Git.

## Evidence from the original loader

`tools/trace_gmf.py` executes the verified original `func_800B2958` at
`0x800b2958` under the existing PowerPC harness. The file reader copies bytes
from the selected container and records each requested read. Allocations are
bounded. The original CPU parsing, sorting, texture-size calculations, and
texture initialization code execute; GX setup calls record their arguments.
Cache maintenance is stubbed, and no GPU rendering occurs in this trace.

For every supported file the trace consumes the whole file and records each
texture's data offset, width, height, format, and mipmap flag, plus palette
offset, format, and entry count for C8. Native metadata matches those records
exactly. The trace also follows the relocated name references to their captured
GX textures, so the font comparison selects icons by their actual names rather
than assuming texture order. This establishes the tested texture-only path; it does not establish
equivalence of the complete GDS loader.

The portable reader is `port/gmf_textures.cpp`. It validates file offsets and
reads big-endian integers explicitly. Its current layout is:

| File location | Recovered use |
| --- | --- |
| `+0..15` | GMF2 magic and additional header words; `+12` is file length in this subset |
| `+16..63` | 48-byte GDS header; `+16` geometry count, `+20` texture slot count, `+28` name count |
| `+64` | Must be zero for the supported texture-only path |
| `+68` onward | 12-byte texture reference slots; first two words contribute unique descriptor IDs |
| After reference slots | Sorted unique descriptors, 44 bytes each, followed by optional 44-byte setup descriptors |
| Texture descriptor `+36,+37` | Width/height exponents, dimensions are powers of two |
| Texture descriptor `+40` | Setup descriptor offset, or `0xffffffff` for the original default |
| Setup descriptor `+0,+1,+7,+12` | Mipmap flag, GX format, palette format, big-endian 16-bit palette entry count |
| After descriptors | Eight-byte name records: four-byte token and texture slot index |
| After names | Texture payloads aligned to 32 bytes, with palettes after C8 payloads |

The original default without a setup descriptor is mipmapped CMPR. Payload
size follows `func_800B2870` and `func_800B272C`: each mip level rounds both
dimensions up to eight pixels before multiplying by the format size. The
native reader validates the entire chain but currently exports/displays only
the base level. A fixture with the complete background mip chain verifies
this sizing and subsequent offsets against the original reader.

## Supported pixel formats

| GX value | Format | Native conversion |
| --- | --- | --- |
| 6 | RGBA8 | Four-by-four tiles with separate AR and GB planes |
| 9 | C8 | Eight-by-four index tiles, RGB5A3 palette (TLUT format 2) |
| 14 | CMPR | Eight-by-eight tiles containing four compressed four-by-four blocks |

CMPR uses GameCube interpolation weights 5/8 and 3/8 in its opaque four-color
mode. The three-color mode retains interpolated RGB for the transparent
selector and sets its alpha to zero. RGB5A3 handles both opaque five-bit color
and four-bit color with three-bit alpha.

Current bounds are 32 MiB per container, at most 4,096 slots/names, and texture
dimensions from 8 to 1,024. Other formats, palette formats, or geometry paths
fail explicitly. `LEVEL.gmf`, `WARTITLE.gmf`, and `REDWAR.gmf` contain geometry
and remain unsupported by this texture reader. Their general header inspection
continues to work. The title meshes are a next loader target.

## Independent verification

`tools/verify_textures.py` checks native metadata against original loader traces
and compares every exported RGBA byte with a separately compiled reference.
`tools/texture_oracle.py` downloads three unmodified source files from
[Dolphin commit 2c54ee94c1bed2b958478e302307be4d056321a5](https://github.com/dolphin-emu/dolphin/blob/2c54ee94c1bed2b958478e302307be4d056321a5/Source/Core/VideoCommon/TextureDecoder_Generic.cpp),
verifies fixed SHA-256 hashes, and builds its software decoder with small
dependency shims. Dolphin's GPL headers and notices remain intact. The reference
is cached under ignored `tools/local/texture-reference`, is used only for tests,
and is not linked into the native viewer. The native decoder is a separate
implementation.

Passing checks cover:

- All 89 textures in 16 real containers: 4,628,480 pixels.
- Mipmap sizing and explicit opaque/transparent/equal-endpoint CMPR fixtures:
  5,152,896 pixels in total, counting the real files and fixtures.
- Rejection of three geometry containers and eight malformed/unsupported inputs.
- PNG chunk CRCs, decompression, dimensions, and pixel framing.
- A real visible Win32 window under hidden-console startup, GDI painting, client
  capture, exact background center pixel, and arrow-key texture navigation.

Reports are in `build/pc/texture-verification.json`; exports include BG1.png and
FONT.png, and actual window captures include window-preview.png and
character-preview.png. The report records source, asset, executable, and
reference hashes. The project status tool rejects stale verification evidence.
These tests verify static texture conversion and the new window adapter; they
do not verify the original GPU, scene composition, or game frame rendering.

## Next rendering work

Font setup, color/icon controls, and post-printf formatted alignment now draw
the original atlases; see [FONTS.md](FONTS.md). Localized menu labels, animated
selection panels, and the footer now draw in the preview documented in
[FRONTEND.md](FRONTEND.md).
Recover the remaining geometry/material paths for the title artwork and connect the
frontend's real state transitions to PC input and timing. A playable arena
then requires character animation, movement, collision, combat, and audio.
