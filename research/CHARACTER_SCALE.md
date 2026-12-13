# Default Tom/Jerry size audit

Audited 2026-10-13 against the verified NTSC-U GameCube DOL and the user's
original GCD assets. The normal standing-idle models already have the correct
relative size in the native kitchen. No model-size change was warranted.

At idle frame zero, their mesh heights, including ears, are:

| Character | Original world height | Native world height |
| --- | ---: | ---: |
| Tom | 18.42835976 | 18.42835999 |
| Jerry | 10.01041645 | 10.01041699 |

Tom is **1.840918 times Jerry's height in that pose**. This is a posed mesh
measurement, not a fixed ratio of their silhouette heights throughout animation.
At 0.15 seconds, Tom's idle crouch measures 17.59913 while Jerry's extended pose
measures 11.12487; both still agree with the original animation and render code.
Different camera depth also changes their apparent size on screen.

## Original rendering evidence

The audit follows the original normal player matrix path, rather than treating
the GCD geometry normalization factor alone as proof of gameplay size:

- `CPlayer::Process` at `0x80041C24` passes the player's matrix and facing vector
  to `MATHS_SetMatrixToFace` (`0x80003A0C`). The latter normalizes the facing basis;
  it has no character-specific scale input. Direct execution for five horizontal
  facing directions produces three unit-length axes, within float rounding.
- At `0x80041E44`, that same matrix is passed in r8 to `CPlayerAnim::Process`
  (`0x80039848`), which retains it at animation-instance offset `0x960` at
  `0x80039A6C`.
- `PreRenderProcess` copies that pointer to render-info offset `0x1C24` at
  `0x8003B4C4`. `CHR_RenderSkinnedCharacterWithJointset` reads it at `0x800B0C04`.
- The character renderer calls `0x800B6AA8` with that matrix and the selected
  original geometry node. Executing this helper multiplies the nine basis
  coefficients by the node's quantization factor and copies translation.
  The detailed Tom node uses 1/1024 and Jerry uses 1/2048. These factors convert
  their respective raw coordinate encodings; they are not an additional
  instruction to halve Jerry's already converted native vertices.
- The original character table at `0x8017D468`, stride `0xD8`, identifies Tom as
  entry zero and Jerry as entry one by their embedded asset paths.

The verifier executes the original facing and render-matrix helpers and the
original software skin kernel. It applies the captured original render matrix
to the kernel's raw output, then compares the result with native exported
vertices. Six poses (initial, middle and final loop sample for each character)
cover **20,526 unique vertex/time checks**, with maximum world-coordinate error
**0.00000821**. All rendered triangle corners are compared, including repeats.

Run the independent audit with the configured research Python:

```powershell
$taskConfig = Get-Content tools/local/research-config.json -Raw | ConvertFrom-Json
& $taskConfig.python tools/verify_character_scale.py --native-exe build/pc/wotw_core.exe
```

`build/pc/character-scale-verification.json` records the original instructions,
measured heights, executable hash, source hashes and asset hashes. The audit was
rerun successfully with the all-clip animation build, SHA-256
`3d0ee7d9e960fbd3bef0f0b4e78bb728adeaa6b0aaf7e84470589027bbe9d123`.
It is now included in `run_research.ps1`.

## Visual comparison

`build/research/character-scale-same-camera.png` is a native kitchen capture with
camera parameters `110.556045,12,140,61,8,106` (yaw, elevation, distance, target
X/Y/Z). This yaw makes the two fixed spawn positions equal in camera depth.
`character-scale-comparison.png` crops and enlarges the same region uniformly,
without independently resizing either character.

The earlier `tom-jerry-idle.gif` uses separate inspection cameras: distance 40
for Tom and 25 for Jerry, with separate target heights. It enlarges Jerry in his
panel and must not be used to judge relative in-game size.

This audit covers the normal default standing idle and original scale path.
Spawn placement, floor adjustment, camera and lighting remain preview choices.
Facial morphs and exceptional gameplay states are outside this measurement.
