# Original Tom and Jerry models in the kitchen

Added 2026-10-13. The native kitchen now displays the original detailed Tom and
Jerry meshes, textures and skeletal poses recovered from the user's verified
GameCube disc. These are actual three-dimensional meshes, including ears,
whiskers, hands, feet and facial geometry. They share the room's perspective,
depth buffer and camera controls.

Open `KitchenMap.cmd`, or select A FRIDGE TOO FAR through `QuickGame.cmd`.
The existing arrows/WASD/zoom/reset controls inspect the scene. The two instances
are a fixed preview placement independent of the selected four-player roster.
They now play all original body clips, initially selecting standing idle; see
[CHARACTER_ANIMATIONS.md](CHARACTER_ANIMATIONS.md) and
[IDLE_ANIMATION.md](IDLE_ANIMATION.md). F now enables normal idle/walk/run keyboard
movement; see [PLAYER_MOTION.md](PLAYER_MOTION.md). Space jumps in player mode
and P pauses; see [PLAYER_JUMP.md](PLAYER_JUMP.md). Full original physics/collision,
player spawning, HUD and combat remain separate work.

## Original data and pose reconstruction

| Asset | Bytes | Skeleton joints | Animation records | Detailed triangles |
| --- | ---: | ---: | ---: | ---: |
| `GFX/CAST/TOM/tom.GCD` | 1,451,538 | 44 | 89 | 6,383 |
| `GFX/CAST/JERRY/JERRY.GCD` | 1,666,138 | 44 | 91 | 5,258 |

Both are extracted by `tools/prepare_pc_assets.py`. No game content is committed.
Their SHA-256 values are recorded in the ignored export and verification reports.

The original `LoadCharacterFromMemory` wrapper at `0x8003EAC4` calls
`CHR_Main_LoadCharacterWithFunction` at `0x800AF188`. The latter invokes the GMF
reader, followed by skeleton and animation relocation and skin-weight validation.
`trace_gmf.py` now has a character mode that executes that original loader with
the same bounded file and allocator callbacks as the environment research.
Default GMF tracing is unchanged. Both GCD files are consumed completely.

The full loader exposes two geometry entries per character. Entry zero supplies
the detailed model used here. The export retains the referenced texture table,
including the lower-detail entry's texture, while drawing only entry zero.
The scene's character translation fields are uninitialized until instance
rendering; these must not be mistaken for authored room positions.

`CHR_ReturnFrameConstructor` at `0x800B0914` selects the default idle ID 12
(Tom index 9, Jerry index 10), initially at frame zero.
`CHR_CalculateCharacterJoints` at `0x800B08EC` supplies the original
44 skin matrices. The exported positions apply each vertex's three joint
indices and unsigned-byte weights, with the original geometry scale (Tom
1/1024, Jerry 1/2048). Weight sums are checked against 255, joint references are
bounded, and the resulting positions are finite. Initial pose and original joint
tracks are constructed during preparation. Native idle playback applies those
joint weights each frame; the Windows runtime reads the portable output.
It never executes PowerPC instructions or reads the original DOL.

Normal directions are skinned for a simple directional-light approximation,
stored in vertex colours. This is not the original game's lighting/material
pipeline. Facial morphs, expression updates, costumes, gameplay animation transitions,
native evaluation beyond the prepared clip tracks, and animation-driven movement
are not yet implemented.

## Portable representation and placement

Each ignored `.wcm` file uses a big-endian WCM1 format:

| Offset | Content |
| --- | --- |
| 0 | WCM1 magic |
| 4 | Export size |
| 8/12 | Original GCD size and CRC32 |
| 16/20 | Texture and triangle counts |
| 24/28 | Joint count (44), animation ID (12) |
| 32 | Forty-byte texture records: dimensions, GX format, mip flag, data/palette offsets, palette count/format, wrap modes |
| After textures | Eighty-four-byte triangles: detailed mesh index, texture index, primitive flags, three XYZ/UV/RGBA vertices |

Native loading validates the original source binding, exact target-build counts,
texture dimensions/formats/data ranges, triangle references, finite bounded
vertices and UVs. Models use six decoded CMPR textures (four Tom, two Jerry),
adding 20,480 pixels to the existing room resources. Higher-detail rendering
uses the corresponding subset of those textures.

The PC preview places Tom at X/Z 45/100 and Jerry at 77/112, facing the initial
camera. Each model's lowest posed vertex is grounded at floor Y=0. Their
original relative scale is preserved. Placement and facing are preview choices,
not claimed as recovered original spawn points. The combined renderer has
27,982 triangles: 16,341 environment, 6,383 Tom, and 5,258 Jerry. Position-only
environment helper surfaces retain the existing special-material boundary.

The [default-size audit](CHARACTER_SCALE.md) independently checks the original
player facing and render matrices as well as skinning. It confirms the existing
size: Tom is about 1.84 times Jerry's mesh height at idle frame zero. Isolated
model views use different camera distances and are unsuitable for comparing
their relative size.

`--kitchen-info` and `--export-kitchen-texture` continue to inspect the environment
asset independently. The additional CLI commands are:

```powershell
build/pc/wotw_core.exe --character-info game/assets/files
build/pc/wotw_core.exe --export-character-model game/assets/files 0 build/research/tom-model.png
build/pc/wotw_core.exe --export-character-model game/assets/files 1 build/research/jerry-model.png
build/pc/wotw_core.exe --export-character-texture game/assets/files 104 build/research/model-texture.png
```

Texture indices 104 through 109 inspect the six added textures. Model indices
zero and one select Tom and Jerry for an isolated mesh view.

## Verification

`tools/verify_character_models.py` freshly executes the original loaders, frame
constructor and joint calculator and checks export identity. It also runs the
original software skin kernel at `0x800B1568` for all detailed position arrays.
The research harness emulates only the kernel's single-lane quantized memory
loads/stores (`psq_l`/`psq_st`); its matrix/weight arithmetic executes the original
instructions. This is a bounded scalar skin check, not a complete GameCube GPU
or paired-single emulator.

The **6,842 distinct referenced body vertices** agree within 0.00002 world units.
Observed maximum differences are about 0.00000371 for Tom and 0.00000186 for
Jerry, reflecting scalar floating-point rounding. All **20,480 texture pixels**
match the unchanged pinned Dolphin decoder. Native isolated views verify visible
mesh rendering; their captures and the kitchen scene are also inspected visually.
Seventy-eight malformed/missing model, motion and changed-source fixtures,
including texture-index overflow, are rejected, along with eleven invalid CLI
arguments.

The existing kitchen and Quick Game suites exercise the combined scene's camera,
menu entry/back navigation, and 24 repaint/resize checks with stable GDI resources.
The full runner includes this separate model suite and binds the combined status
to current source, asset and executable hashes.

Ignored evidence:

- `build/research/character-export.json`
- `build/pc/character-model-verification.json`
- `build/research/tom-model.png`
- `build/research/jerry-model.png`
- `build/research/kitchen-characters.png`
- `build/research/character-model-full-run.log`

Default idle joint tracks and native skinning now drive the bodies; see
[IDLE_ANIMATION.md](IDLE_ANIMATION.md). Next model work is facial expression
updates and other animation states, then roster-based instances and player
movement with map collision.

The full regression runner passed on 2026-10-13 with executable SHA-256
`42102e8d4a50c469028786244054678db12eff1717b71b68456b66ef2d148178`.
The current combined status includes `native_character_models`, `native_kitchen`
and `native_idle_animation`, plus the integrated Quick Game window checks. All recorded source/asset/executable
hashes agree, and the test windows close after verification.
