# Original overhead player markers

The PC arenas now draw the original numbered arrows above Tom (blue 1) and
Jerry (red 2). They follow animated skeleton joint 6, including jumps, and face
the camera horizontally. Fight Settings > Player markers controls their
visibility. Confirmed preferences apply to Quick Game and direct arena launches.
H still toggles the bottom battle HUD independently.

The remaining two numbered meshes are recovered and validated, but the preview
still spawns two actors. Four meshes do not imply four-player gameplay.

## Original evidence

The matching local DOL references `GFX\\HAUNTED\\SHADOW.PS2` at `0x800F69B4`.
Its local disc file is `GFX/HAUNTED/SHADOW.gmf`. This shared container holds the
four `HA1P` through `HA4P` meshes; the original initialization at `0x8003CE3C`
copies their geometry records. They are textured world-space geometry, rather
than text added to the HUD.

The color setup at `0x8003CF44` reads the RGB table at `0x8017EFB4` and calls
`0x800B2124`. The exporter executes that original tint routine, preserving its
clamp/doubling and packed vertex-color conversion. Each numbered marker has four
triangles and a 32-by-64 RGBA8 texture. The mesh node's scale is `1/4096`.

The complete marker placement/render method at `0x8003CFF8`:

1. Checks the marker flag at `0x801A5C00` and the existing-transform freeze gate.
2. Selects the owner marker slot and character attachment joint.
3. Uses `CHR_ReturnSkinnedJointPosition`, the animated skin matrix and the owner
   world matrix to place the marker.
4. Adds the shared height 8 plus the per-character height (1.7 Tom, 1.8 Jerry).
5. Builds a horizontal camera-facing basis with `MATHS_SetMatrixToFace` and the
   original node scale. Coincident camera/owner X/Z uses direction `(1,0,0)`.
6. If enabled at `0x8017EFEC`, blends Y as `fma(current, .4, previous * .6)`
   when the prior height is nonzero, then submits the selected geometry.

The joint bind points are read from the original parsed GCD skeletons, rather
than inferred from screenshots. `player_marker_matrix` preserves the original
multiply/FMA order for skin and world transforms.

## PC adapter and resource format

`tools/export_player_markers.py` executes the original bounded GDS parser, tint
routine and GCD readers. It writes `GFX/HAUNTED/player_markers.bin` (`WPM1`,
1592 bytes): source size/CRC, counts, smoothing default, two character anchors,
four scales, texture metadata and raw GX triangle vertices. Initial instance
transforms are discarded because the original render method replaces them.
The native loader validates the full export, texture bounds, joint indices,
finite coordinates and matching shared container before publishing it.

The PC renderer uses its existing software camera, texture sampler, depth buffer
and transparent sorting. Marker geometry stays separate from the actor and
environment geometry. The two actors retain stable player numbers when switching
the controlled character. Repainting/camera changes cannot advance smoothing;
pause freezes it, hiding markers stops its updates, and restart/explicit animation
rewind clears history.
Smoothing advances once per changed posed snapshot in this preview. Exact
console render cadence, full GX material passes and the complete CPlayer render
state machine are separate work.

## Verification

```
python tools/export_player_markers.py
python tools/verify_player_markers.py --native-exe build/pc/wotw_core.exe
```

The latter runs the full original placement routine with only render submission
intercepted. It compares 540 first/middle/last poses from all 180 installed body
clips against the production native transform, varying owner transforms, camera
directions, all four marker slots, previous heights and smoothing. Original
disabled/uninitialized frozen gates are checked separately. Native integration
performs 169 checks across thirteen arenas for movement/jump following, camera
facing, toggles, pause, restart and stable forced repaint. Ten malformed/source
fixtures must fail without changing installed assets. Existing Quick Game tests
and the zero-gain music transition test also alternate the setting across every
arena through the actual frontend entry path.

Reports bind the original DOL, GCD/animation/marker assets, source files and
current executable. This does not establish original timer, score/round display,
CPU, multiplayer, collision or complete match flow.
