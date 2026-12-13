# Tom and Jerry: default idle playback

The native kitchen now plays both original normal standing idle animations.
Open `KitchenMap.cmd`, or select A FRIDGE TOO FAR through `QuickGame.cmd`.
The bodies animate continuously without keyboard input. Camera orbit, pan,
zoom and reset preserve animation time; returning to the menu pauses playback.
The two preview placements remain independent of the selected player roster.

## Original clip and timing

The original `CPlayerAnim::Reset` starts state 9. Its fourteen-byte state-table
record at `0x8017D03C + 9 * 14` returns to state 9 and binds animation ID 12.
`StartNewAnim` adds the held-object variant; the preview uses the normal
empty-handed variant zero. IDs 13/14 are other held-object variants, not the
normal idle used here. `CPlayerAnim::Initialise` maps IDs to the character's
animation records through `CHR_ReturnAnimWithID` at `0x800AF42C`.

| Character | Original ID | Record index | Source frames | 60 Hz samples | Loop period |
| --- | ---: | ---: | ---: | ---: | ---: |
| Tom | 12 | 9 | 20 | 39 | 0.65 s |
| Jerry | 12 | 10 | 12 | 23 | 23/60 s |

The original Process path uses `30.0 / u8FramesPerSecond`, rather than assuming
one source frame per display frame. On the NTSC-U build this is 0.5 at 60 Hz.
Its loop check restarts the source counter at zero once it reaches the
`N - advance - 0.1` boundary. At 60 Hz, the visible samples are therefore
0, 0.5, 1, ... N-1, followed by zero. The loop has `2*N-1` samples.

The research verifier executes that original clock boundary, beginning at
`0x8003A2F8`, for three complete loops of each character. It provides a bounded
player/owner context and stops before unrelated animation-state behavior.

## Native skeletal playback

`tools/export_characters.py` now exports the default idle starting pose in WCM1
(pose ID 12), plus an ignored WCA1 companion file for each character.
`CHR_ReturnFrameConstructor` and `CHR_CalculateCharacterJoints` evaluate the
original animation at each half-source-frame sample during preparation.
The original joint interpolation and hierarchy evaluation supply all 44 matrices.

WCA1's forty-eight-byte big-endian header contains its size, original GCD
size/CRC32, matching WCM size/CRC32, animation ID, source frame count, sample
rate, sample count, skin-vertex count and triangle-corner count. The body contains:

- Thirty-two-byte source vertices: scaled bind XYZ, unit normal, three joint
  indices, three byte weights and two reserved zero bytes.
- A four-byte source-vertex index for every detailed triangle corner.
- Forty-four original 4x4 joint matrices per sample.

The unique detailed vertex counts are 3,710 Tom and 3,132 Jerry. Native loading
checks source/model bindings, counts, finite bounded positions/normals/matrices,
joint references, weight sums, triangle-corner references and affine matrices.

`kitchen_animation_time` selects a sample from elapsed seconds and applies the
original joint weights to positions and normals in C++. It preserves the model
UVs and texture references and recalculates approximate directional shading.
The floor/root anchor stays fixed at the initial pose's height; each frame is
not re-grounded, so the original body motion is retained.

The Win32 viewer supplies elapsed wall time through a separate tick callback.
Painting and resizing only redraw the current pose. The menu tick advances the
kitchen clock only while that arena is visible. CLI exports and tests can seek
a deterministic time. The original executable is used during preparation and
verification only; Windows playback does not execute PowerPC instructions.

The environment's opaque colour/depth layer is cached until the camera changes.
Moving characters render against that saved depth. Translucent room geometry
continues to composite with the moving geometry each frame. The local animated
render benchmark dropped from about 76 ms to about 14 ms per frame, including
the first room render. Actual window cadence depends on timer and rendering load;
elapsed-time playback maintains the original animation speed when frames skip.

## Verification and preview

`tools/verify_idle_animation.py` compares twenty timed native poses against the
original software skin kernel. The cases include sub-tick time, half-source
frames, the last sample, wrap, many complete loops, and long elapsed time.
The **68,420 referenced vertex comparisons** agree within 0.00003 world units;
the observed maximum error is about 0.0000083 after placement and float rounding.
Freshly reconstructed WCA files also match every original sampled joint matrix.

The native clock/camera test checks pose change, camera reset preserving time,
and simultaneous wrap after 14.95 seconds (23 Tom loops and 39 Jerry loops).
The real Win32 map test runs WM_TIMER updates, confirms visible pose changes,
then verifies identical pixels and stable graphics resources during 24 frozen
redraws/resizes. Together with its initial redraw test, that is 48 checks.
The Quick Game suite separately checks idle advancement, camera reset preserving
the current pose, deterministic seeking, and menu entry/back behavior.

The model suite additionally rejects 78 malformed/missing model or motion
fixtures and eleven invalid CLI arguments. Original texture decoding remains
covered by the independent Dolphin pixel comparison.

```powershell
build/pc/wotw_core.exe --character-info game/assets/files
build/pc/wotw_core.exe --character-idle-test game/assets/files
build/pc/wotw_core.exe --export-character-model game/assets/files 0,0.15 build/research/tom-idle.png
```

The animated visual preview is `build/research/tom-jerry-idle.gif`, rendered from
the native mesh frames at 20 frames per second over their common 14.95-second
period. It is inspection evidence, not a runtime animation asset.
Its two panels use different camera distances (Tom 40, Jerry 25), which enlarges
Jerry for inspection. Use the [same-camera size audit](CHARACTER_SCALE.md) to
compare their actual relative size.

The [body-clip browser](CHARACTER_ANIMATIONS.md) now plays every original skeletal
record for both characters. Normal keyboard idle/walk/run movement is now connected;
see [PLAYER_MOTION.md](PLAYER_MOTION.md). Original facial morphs/blinking, other
gameplay states, roster spawning, full physics/collision, combat, HUD and audio
remain future work. Original dynamic lighting/material equivalence is also a separate
target; this view retains the existing approximate character lighting.

The full regression runner passed on 2026-10-13 with executable SHA-256
`42102e8d4a50c469028786244054678db12eff1717b71b68456b66ef2d148178`.
`build/research/idle-animation-full-run.log` records the complete run, and the
combined status includes `native_idle_animation`, current model/kitchen checks
and the integrated Quick Game window. All source, asset and executable hashes
agree. The refreshed animated-render benchmark averaged 13.63 ms per frame.
