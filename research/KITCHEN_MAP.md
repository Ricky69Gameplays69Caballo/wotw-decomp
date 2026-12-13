# A Fridge Too Far: first native 3D map

Implemented 2026-10-13 from the user's kitchen screenshot and original game
assets. Selecting A FRIDGE TOO FAR now opens a native, inspectable 3D room.
The room includes the original tiled floor, stove, extractor hood, refrigerator,
counters, cupboard doors, window/curtains, sink and hanging utensils, along with
the surrounding kitchen. This is the initial healthy room. The screenshot's
active fighters, loose props and damaged sink/water hazard are future work.
The preview now includes original Tom/Jerry models with their default standing
idle animations. Loading and skeletal verification are documented in
[CHARACTER_MODELS.md](CHARACTER_MODELS.md) and [IDLE_ANIMATION.md](IDLE_ANIMATION.md).

## Launch

Double-click `KitchenMap.cmd`, or:

```powershell
.\tools\run_pc_preview.ps1 -View Kitchen
```

The integrated route is `QuickGame.cmd` -> Space -> A FRIDGE TOO FAR -> Enter/A.
Backspace returns to the level selector, then the player screen. B also returns
in menus/browser mode; in player control it performs the belly flop. Other arenas
retain the pending-match dialog.

| Controls in the map | Action |
| --- | --- |
| Left/Right | Orbit the camera |
| Up/Down | Change camera elevation |
| F | Toggle player control / animation browser |
| W/A/S/D | Move the active actor in player control; pan in the browser |
| Shift / Tab | Walk / switch actor in player control |
| Y | Punch; timed fresh taps chain up to three punches |
| J/K / N/M | Browse Tom / Jerry clips in the browser |
| Space | Jump / second airborne jump in player control; pause in the browser |
| B | Belly flop after the second jump; Back in menus/browser mode |
| P / I | Pause / reset actors (restart idle in the browser) |
| Plus/Minus | Zoom |
| R | Reset camera |
| Backspace | Return to level selection (integrated route) |
| Esc | Close the window |

Keyboard locomotion now selects the original idle, walk and run clips, with the
original speed caps and a conservative guard from the rendered floor. See
[PLAYER_MOTION.md](PLAYER_MOTION.md).
Normal unarmed jumps use recovered original thrust/gravity and body clips;
see [PLAYER_JUMP.md](PLAYER_JUMP.md). Second jump and belly-flop descent/recovery
are connected to Space, release/repress Space, then B; see
[PLAYER_BELLY.md](PLAYER_BELLY.md). Full original physics/collision, damage, combat and
HUD remain unfinished. Normal ground punches now use Y; see
[PLAYER_PUNCH.md](PLAYER_PUNCH.md). Map entry currently adapts the recovered
destination 22 selection result to the PC view. It does not execute the complete original match
loader or environment simulation.

## Original assets and recovered geometry

The original `LoadAndInitialise__12CEnvironmentUc` at `0x8002F694` selects the
Kitchen record at `0x80175028` through the table at `0x801752D4`. Its asset
literals resolve to KITCHEN, HEALTHY, DAMAGED and OBJECTS GDS/BAD containers.
`prepare_pc_assets.py` now extracts `GFX/KITCHEN` from the verified local RVZ.

`tools/gmf_scene.py` executes the existing bounded original GMF reader and follows
relocated geometry, primitive and material records. It decodes GX triangle
strips/lists/fans/quads, retaining strip winding. The kitchen requires both
eight-bit and sixteen-bit indices; each attribute's original VCD mode determines
its width independently. Large pieces use sixteen-bit position or UV arrays.

Positions are signed 16-bit triples transformed by the complete authored 4x4
matrix. Static vertex colours use RGB565 or RGB8. UVs use U8/8 or S16/11 fixed
point. Normal arrays are recognized for healthy pieces; original directional
lighting is not reproduced by this initial view.

`tools/export_kitchen.py` combines **265 main room meshes** and **13 healthy
meshes** with their authored poses. The result has **104 referenced textures**
and **16,341 nondegenerate triangles**. Healthy geometry supplies the intact
cupboard doors, refrigerator doors and curtains missing from the base room.
Its GAD animations have not been reconstructed; these are authored static poses.

The original reader consumes all 599,776 bytes of KITCHEN.gmf and 174,976 bytes
of healthy.gmf. Original GDS parsing runs only during preparation/research.
Runtime uses ordinary native C++, with no DOL access or PowerPC execution.

## Portable export and rendering

Ignored `GFX/KITCHEN/kitchen_map.bin` uses the big-endian WKM2 format:

| Offset | Content |
| --- | --- |
| 0 | WKM2 magic |
| 4 | Export size |
| 8/12 | Main container size/CRC32 |
| 16/20 | Healthy container size/CRC32 |
| 24 | Texture count |
| 28 | Combined mesh count |
| 32 | Triangle count |
| 36 | Forty-four-byte texture records: source index, dimensions, GX format, mip flag, data/palette offsets, palette count/representation, wrap modes |
| After textures | Eighty-four-byte triangles: mesh index, texture index, original primitive flags, then three vertices of five floats (XYZ/UV) and four colour bytes |

`port/kitchen_map.cpp` validates sizes, source bindings, indices, finite bounded
vertices, dimensions, pixel-data bounds and aggregate decoded texture budget.
Texture decoding reuses the already verified native GX decoder.

The software 3D renderer supplies perspective projection, near-plane clipping,
inverse-depth testing, perspective-correct UV/colour interpolation, bilinear
texture sampling, wrap modes and opaque/translucent passes. It retains authored
vertex colours and caches opaque room colour/depth until the camera changes.
Animated models render against that depth, with translucent room layers
composited each frame. The existing
Win32 back buffer continues to present the complete frame in one copy.

Position-only surfaces without a material are preserved in the export but
excluded from this first draw path. They require the original special material
passes and otherwise appeared as incorrect white solid panels. General PSR
materials, lighting, shadows and animation are not claimed as reconstructed.
The 1280x656 camera is a PC approximation guided by the screenshot, with controls
for inspecting the actual 3D geometry. The original dynamic match camera and
GPU/mipmap sampling are separate targets.

## Verification

`tools/verify_kitchen.py` checks fresh original-reader export identity and native
mesh/texture counts. All **470,592 decoded texture pixels** are compared with
the pinned, unchanged Dolphin decoder. Geometry attribute parsing, transforms,
index widths and strip conversion are represented in the original export;
there is no original GPU render comparison.

Independent native raster fixtures check submission-independent depth, a
sloped texture gradient requiring perspective interpolation, a triangle crossing
the near plane and rejection behind it. Four camera views produce distinct
textured frames. Seventeen malformed export/source fixtures and four invalid
camera requests are rejected.

The real Win32 map suite dispatches thirteen camera keys and checks visibility,
paint, capture and navigation. Forty-eight forced redraws/resizes, before and
after real idle timer updates, restore
identical pixels and stable GDI counts. The Quick suite separately enters the
kitchen through level selection, checks orbit/reset pixel changes, and returns
through the selector and player menu. Normal gameplay remains unimplemented.

Ignored evidence:

- `build/pc/kitchen-verification.json`
- `build/research/kitchen-map.png`
- `build/research/kitchen-window.png`
- `build/research/quick-game-blue.png.kitchen.png`
- `build/research/kitchen-full-run.log`

Next steps are the original map camera/material passes, healthy/damaged GAD
animation, kitchen.TEC collision data, prop placements and hazard state, then
other character animation states and player simulation. Keep those original behaviors
separate from the current PC inspection camera.

The complete runner passed on 2026-10-13 with native executable SHA-256
`42102e8d4a50c469028786244054678db12eff1717b71b68456b66ef2d148178`.
The combined status includes `native_kitchen`, the retained original CPU suites,
and the integrated Quick/map flow, plus default idle playback. All
source/asset/executable hashes agree; the refreshed full run is recorded in
`build/research/idle-animation-full-run.log`.

The 2026-10-14 keyboard locomotion build passed the complete regression and
fresh all-clip checks. See [PLAYER_MOTION.md](PLAYER_MOTION.md) for current
controls, original movement bindings and validation evidence. The original TEC
collision prefix has also been audited; see [KITCHEN_COLLISION.md](KITCHEN_COLLISION.md).
