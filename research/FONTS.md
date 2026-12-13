# Original font setup and native text

The PC executable now draws the game's FONT (gold) and FONG (silver/white)
atlases using recovered glyph metrics and text layout, including color changes,
controller icons, and multiline alignment. A static preview includes both
styles, centered text, button prompts, and highlighting over BG1. This is development artwork;
the game menu state machine and playable matches remain unfinished.

## Launch and inspect

Run the complete local workflow first; it extracts font metrics automatically:

```powershell
& .\tools\run_research.ps1
& .\tools\run_pc_preview.ps1 -View Text
```

Esc closes the preview. Close its window before rebuilding the executable.
The existing `-View Fonts` option displays atlas textures rather than laid-out text.

```powershell
& .\build\pc\wotw_core.exe --font-info .\game\assets\files
& .\build\pc\wotw_core.exe --layout-text .\game\assets\files 0 0 0 30 546f6d
& .\build\pc\wotw_core.exe --layout-formatted .\game\assets\files 1 0.5 0.5 0.04 3 546f6d0a4a65727279 7f7f7f7f
& .\build\pc\wotw_core.exe --export-font-preview .\game\assets\files .\build\pc\font-preview.png
```

Layout arguments are asset root, style (0 FONT / 1 FONG), x, y, requested height,
and hex-encoded game text bytes, optionally followed by an eight-digit RGBA
value. The first example encodes `Tom`. The game uses
single-byte character lookup, not UTF-8. JSON output contains atlas rectangles,
shader indices, colors, interface flags, and float bit patterns for coordinates
and measured width. The formatted command inserts a 16-bit flags argument before
the text; its example centers `Tom` and `Jerry` on separate lines. Coordinates
are normalized against the game's 640-by-448 display dimensions; the preview
maps them onto a new 640-by-480 PC canvas.
The native formatted API accepts text after printf expansion. It does not yet
implement the original variadic printf interface. Localized frontend text now
loads through the separate label API documented in [FRONTEND.md](FRONTEND.md).
Already extracted assets and metrics suffice at runtime; the native executable
does not execute PowerPC instructions or require the DOL for this preview.

## Evidence from original instructions

`tools/trace_fonts.py` executes the verified GTJE5L DOL under the PowerPC harness:

| Address | Observed role |
| --- | --- |
| `0x8000ab50` | CFonts initialization |
| `0x8001009c` | Sprite constructor, called for both icon arrays before font initialization |
| `0x800fc5f8` | 124 primary glyph records, five bytes each |
| `0x800fc864` | 50 accent records, five bytes each |
| `0x800f6ca1` | 256 character classification bytes used for case aliases |
| `0x8000afb4` | Text draw path |
| `0x8000bc6c` | Separate width measurement path |
| `0x800b42ec` | Graphics submission boundary where glyph quads are captured |
| `0x800b44ec` | Graphics submission boundary where icon quads are captured |
| `0x8000b91c` | Formatted-string wrapper and alignment |
| `0x800826d0`, `0x80082d10` | Original vsprintf and strtok, executed during formatted traces |
| `0x800b6a90`, `0x800b6a98` | Original screen dimension queries, returning 640 and 448 |

Glyph table bytes are character code, x0, y0, x1, y1. They describe rectangle
corners, not width/height. Original initialization expands each record to a
16-byte sprite and builds a 256-entry lookup. Character classification bit 2
also installs a primary alias at code minus 32. Accents have their own lookup
without this case alias. Later records overwrite earlier mappings, including
the duplicate apostrophe. FONT and FONG share primary geometry and parameters;
the original accent overlay uses FONT for either primary style.

Primary defaults are nominal height 30, missing-character space 10, spacing 0,
and horizontal scale 0.8. Accent defaults have height 17 and the same other
values. The trace reads these from the initialized object, rather than assuming
they follow the raw tables. Guards check the bounded initialization object.

Shader lookup and texture dimension calls have controlled boundary responses;
original CPU constructors, initialization, sprite setup, layout, formatting,
tokenization and width instructions execute. The original GMF loader's relocated
name references independently establish the atlas selection and icon dimensions.
Drawing captures quad arguments before GPU work. The trace does not render the
original GPU or run the complete game initialization.

## Preserved behavior and current limits

`port/font.cpp` uses portable records and emits `TextQuad` values before the PC
raster adapter. Supported behavior includes missing-character advance,
newlines (10), tabs (9), accents, and half-size control (11) followed by a byte.
The original draw path retains the previous accent width and height until
another accent. Subsequent advance can therefore depend on an earlier accent;
newlines also include that retained height. Tabs advance by four times the last
base glyph width. These quirks are preserved by the native layout.

Width measurement is a different routine. Newline, tab and half-size controls
are measured as missing glyphs even though drawing treats them specially.
Compiler float contraction is disabled and original fused operations use
explicit `std::fmaf`; comparison checks exact float bit patterns.

Color control 7 consumes an operand byte. ASCII `1` selects the original
highlight `[199,100,0,127]`; ASCII `0` restores the explicit base color. Other
operands leave the current color unchanged. With no supplied color, normal text
uses the original `[127,127,127,127]`. A reset without a base color is rejected
because the original path would dereference a null pointer. The GPU submission
converts each channel's low byte: values 0..126 double, and 127..255 saturate.

Icon control 8 accepts `x/o/t/s/i/d` and their uppercase forms. These select
BUTX, BUTC, BUTT, BUTS, INFI and DPAD. The names retain the game's PS2 conventions;
the GameCube artwork shows its actual buttons. Uppercase doubles draw size.
Original positioning and advance depend on mutable sprite sizes: INFI uses
BUTS dimensions for positioning, and all icons advance using BUTX's current
width. Width measurement uses BUTX's aspect ratio and doubles uppercase
`D/O/S/T/X`, but not `I`. Constructors establish initial scale 1. The native
layout preserves these quirks and carries sprite state across formatted lines.
Each standalone layout call currently starts from a fresh initialized object;
persistent state across separate menu draw calls is a future integration task.

Formatted layout preserves the wrapper's flags:

| Flag bit | Behavior |
| --- | --- |
| 1 | Subtract half the measured line width from x |
| 2 | Vertically center lines using the original odd/even line rules and 20% gap |
| 4 | Subtract the full measured line width from x; combines with bit 1 |

Other 16-bit flag bits do not affect layout. Without bit 2, line advance uses
the original fused operation with `0.33333298563957214`, approximately four
thirds of requested height. The wrapper counts empty lines before tokenization,
then original strtok skips their tokens, so leading and consecutive newlines
affect centering without emitting blank-line draws. A terminal newline is not
counted. Each token starts with the base color again.

Embedded NUL, incomplete controls, unknown icon operands, overlong text and
invalid coordinates fail explicitly. Inputs are bounded to 240 bytes, absolute
x/y at most 4096, and requested height above zero and at most 512. The separate
frontend label path loads actual menu strings; state transitions remain pending.

## Extracted metrics and verification

`game/assets/files/GFX/SFX/font_metrics.bin` is ignored game data. Its fixed
1,246-byte WFM2 layout is a 16-byte big-endian header (magic, length, counts),
two 16-byte parameter records (height, space, signed spacing, float scale bits),
620 primary table bytes, 250 accent table bytes, 256 classification bytes,
24 bytes of display dimensions/default color, and six eight-byte icon records
(shader, width, height). The reader checks exact length, dimensions, scale,
rectangle ordering and unique icon shaders. Preview composition also checks
the metrics against actual atlas dimensions before sampling.
No extracted tables or atlas data are included in source control.

`tools/verify_fonts.py` checks the actual native executable against original
initialization, draw and measurement instructions. The current passing report
at `build/pc/font-verification.json` covers:

- 174 glyph records, lookup tables and defaults for both styles.
- 1,820 deterministic text cases, with 11,278 quads and 1,820 measured widths,
  including all color operands and both sizes of each controller icon.
- 888 formatted text cases and 5,621 quads, covering all alignment combinations,
  empty-line quirks, color resets, icons, and exact float bit patterns.
- Twenty-five malformed metrics or unsupported text/coordinate rejection cases.
- Every pixel of the 640-by-480 preview (307,200 pixels), using an independent
  raster adapter fed by original quad traces rather than native layout output.
- A visible Win32 preview window, its client capture and painted center pixel.

The preview uses a new nearest-neighbor raster policy and alpha composition.
The pixel comparison verifies that policy against original draw requests;
it does not establish original GPU sampling or whole-frame equivalence.
Atlas decoding is covered separately by the texture verification suite.
Reports record DOL, source, executable and extracted metrics hashes. The status
tool rejects stale evidence. These partial font paths are reported separately
from the 17 completely reconstructed isolated routines.

The portable draw output now serves actual frontend labels, selection panels,
shared alpha animation, and footer prompts; see
[FRONTEND.md](FRONTEND.md). Menu rendering now persists controller-icon sizes
between calls and frames; this is verified by repeated Options frames and fixes
the B-footer advance that depends on the previous A-sprite size. General font
state beyond these icon sizes remains pending. The platform approaches in
[PORT_REFERENCES.md](PORT_REFERENCES.md) can guide a future GPU backend.
