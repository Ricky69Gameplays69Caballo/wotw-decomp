# Tom and Jerry: all original body clips

The corrected jump build passed fresh verification of all 180 clips on
2026-10-14, including 355,872 original matrices and 1,845,606 vertex/time
comparisons. Executable SHA-256:
`c6464c16072caf33b95a3d0074faf367748c644d9bac6d72e79f421ac3822fe6`.
See [PLAYER_JUMP.md](PLAYER_JUMP.md) for the current controls and full run logs.

The native kitchen can now play every skeletal animation record in the original
default Tom and Jerry character files. Their default standing idle remains the
initial selection. The animation browser preserves the preview positions and
verified character sizes. F enables keyboard locomotion; its controls and the
recovered original idle/walk/run rules are in [PLAYER_MOTION.md](PLAYER_MOTION.md).
Space jumps in player control and P pauses; normal jump physics and clip bindings
are documented in [PLAYER_JUMP.md](PLAYER_JUMP.md).

Open `KitchenMap.cmd`, or enter A FRIDGE TOO FAR through `QuickGame.cmd`.

| Key | Action |
| --- | --- |
| F | Toggle player control / animation browser |
| J / K | Previous / next Tom body clip |
| N / M | Previous / next Jerry body clip |
| I | Restart both default standing idles |
| Space / P | Pause / resume both animation clocks in the browser |
| Arrows / WASD / +/- / R | Existing camera controls |

The title bar identifies each selected original clip ID and its position in the
catalog. Each character has a separate clip selection and start time. Changing
one clip does not restart the other character. Camera reset preserves both
selections and their phase. These browser controls inspect repeated body clips.
Player control uses normal idle/walk/run/jump/fall/landing bindings and clocks; further
gameplay states, full collision/physics, facial morphs/blinking and held props
remain unfinished.

The disc-conversion step previously encountered a Windows Application Control
block on DolphinTool (WinError 4551). After the user changed Smart App Control
on 2026-10-14, the corrected native build and DolphinTool's `extract -h`
both ran successfully. The regression runner can use already extracted, verified assets with
`-UseExistingAssets`; it still checks the original DOL/manifest, rebuilds the
portable exports and runs the native/original comparisons. This does not
re-extract or re-check the compressed disc image during that run. The current
jump verification follows this route; see [PLAYER_JUMP.md](PLAYER_JUMP.md).

## Original clip inventory and sampling

| Character | Original records | Stored 60 Hz poses | Bank bytes |
| --- | ---: | ---: | ---: |
| Tom | 89 | 3,671 | 10,339,356 |
| Jerry | 91 | 4,417 | 12,440,132 |

The catalog uses the original sixteen-byte animation records, including original
IDs, record indices and frame counts. IDs are not dense and record order is not
sorted by ID. `CHR_ReturnAnimWithID` confirms every record's ID mapping. Carried
object variants and other original records remain available; a clip does not
spawn the missing prop or reconstruct its gameplay event.

`tools/export_character_animations.py` calls the original frame constructor
(`0x800B0914`) and joint calculator (`0x800B08EC`) for every half-source-frame
sample, retaining all 44 original matrices. The native preview plays these
samples at 60 Hz, corresponding to 30 source frames per second. Each clip
previews frames zero through N-1 and repeats after `2*N-1` samples. This matches
the previously verified normal-idle sample convention. Other gameplay states
may have different speed, loop and next-state rules; this viewer does not claim
to implement those rules yet.

Original state-table records zero through five use base IDs zero through five.
`IsCurrentAttackKicking` (`0x80036A04`) identifies states three through five as
kicking. The native kick previews use ID 3. Remaining names are not invented:
the browser preserves the original IDs until their gameplay bindings are decoded.

## Native bank format

The existing WCM1 default mesh and WCA1 idle/skin data are retained. An ignored
WCB1 companion supplies the other tracks. It binds to the original GCD and
validated WCA1 by size and CRC32. WCA1 already binds to WCM1 and the GCD.

The forty-byte big-endian WCB1 header contains magic, total size, GCD size/CRC,
WCA size/CRC, joint count (44), clip count, sample rate (60), and total samples.
It is followed by twenty-byte directory records (original ID, original record
index, frame count, sample count, absolute pose offset), sorted by ID. The rest
contains contiguous sample-major arrays of 44 affine 4x4 matrices.

The loader checks counts, sorted unique IDs, unique record indices, bounded frame
counts, contiguous offsets, exact data coverage, total samples, finite bounded
affine matrices and exact agreement of the bank's ID-12 track with WCA1.
Missing or malformed banks fail loading. Skin vertices, weights, texture UVs
and the original quantization scales are shared across clips.

Exports are written through a temporary file and replaced after completion.
Preparation can reuse an export only when the bank hash, original image content,
model/idle content, DOL and every exporter dependency hash agree with the saved
export report. Original game content stays under ignored local directories.

## Commands and verification

```powershell
build/pc/wotw_core.exe --character-animations game/assets/files
build/pc/wotw_core.exe --character-animation-test game/assets/files
build/pc/wotw_core.exe --export-character-model game/assets/files 0,0.15,3 build/research/tom-kick.png
build/pc/wotw_core.exe --export-character-pose game/assets/files 1,0.15,3 build/research/jerry-kick.bin
```

The selector is `character,time,originalID`; the optional ID defaults to 12,
preserving the previous idle commands. Isolated model views retain separate
inspection zooms and are unsuitable for comparing character sizes.

`tools/verify_character_animations.py` independently reconstructs every original
sample and checks its matrices byte for byte. For each clip it also compares
native start, middle and end poses with the original software skin kernel.
The native control check covers every clip's selection, final sample, wrap,
pause, independent clocks and idle reset. Valid disposable fixtures precede
malformed-bank rejection checks. Reports bind to executable, source and assets.

`run_research.ps1` includes the all-clip verifier and the character-size audit.
`-ReuseBuild` uses the existing executable only after its build manifest validates
against current sources. A current all-clip report can be reused only when its
executable, DOL, source and asset hashes all agree. Other regression suites retain
their normal verification steps.

Validation results are recorded in `build/pc/character-animation-verification.json`
and included in `build/research/summary.json` as `native_character_animations`.

The 2026-10-13 run passed all **180 clips**, **8,088 sampled poses**,
**355,872 original joint matrices**, and **540 native start/middle/end poses**.
The **1,845,606 unique vertex/time comparisons** have maximum error
**0.00001018 world units** (the test threshold is 0.0001). Forty malformed or
missing bank fixtures and eight invalid clip selectors were rejected.

The full regression passed using the existing extracted assets, with executable
SHA-256 `3d0ee7d9e960fbd3bef0f0b4e78bb728adeaa6b0aaf7e84470589027bbe9d123`.
`build/research/all-animations-existing-assets-full-run.log` records that run.
The native default idle, original size ratio, menus, texture/font checks and
48 map redraw/resize checks remain passing. The idle render benchmark averaged
13.44 ms per frame. Fresh disc extraction remains subject to the DolphinTool
Application Control limitation described above.

`build/research/tom-jerry-body-clips.gif` previews IDs 0, 3, 7 and 15 at 20 fps.
Its separate inspection cameras deliberately use different zooms; it is not a
relative-size comparison or a gameplay animation-state sequence.

All clip checks passed again on 2026-10-14 for the keyboard locomotion build.
See [PLAYER_MOTION.md](PLAYER_MOTION.md) for its executable hash, complete
regression log and shared-camera movement preview.
