# Tom and Jerry: normal unarmed jumping

Implemented 2026-10-14 for both original-size characters in A Fridge Too Far.
Reopen `KitchenMap.cmd`, or enter the kitchen through `QuickGame.cmd`, then
press **F** for player control. **Space** jumps, **P** pauses, **WASD** moves,
**Shift** walks, **Tab** switches character and **I** resets both actors.
The animation browser remains the initial mode; Space still pauses there.

Jump requires a new Space press while grounded. Holding Space does not repeat
the jump after landing. A fresh airborne press now queues the original second
jump, followed by B for belly flop; see [PLAYER_BELLY.md](PLAYER_BELLY.md).
Repeated held keydown events do not restart thrust. Focus loss
clears held/pending input, while the existing flight continues. Tab lets the
previous character complete its flight; F and I clear flight state. Pause
freezes position, physics and animation and discards pending takeoff input.

## Original state and clip bindings

The initialized fourteen-byte state table at `0x8017D03C` binds:

| State | Original clip | Default next state |
| ---: | ---: | ---: |
| 12, normal jump | 20 | 14 |
| 14, airborne/fall | 25 | 14 |
| 15, landing | 28 | 9, idle |

Original input bit 2 selects state 12 from idle/walk/run and landing. It takes
priority over the movement bits. Input bit 25 selects landing from fall; normal
jump requires source frame >= 2. Landing has no idle/walk/run input rows and
returns to idle after its clip. A new ground jump can interrupt landing.
The native uses those bindings, the original 0.5 source-frame advance per 60 Hz
tick and the original `frames - 0.5 - 0.1` end boundary. It does not invent an
apex transition: jump enters fall when its original clip ends, unless floor
contact has already selected landing.

| Character | Jump source frames | Fall source frames | Landing source frames |
| --- | ---: | ---: | ---: |
| Tom | 16 | 18 | 3 |
| Jerry | 19 | 11 | 5 |

All poses come from the verified original banks. World height is added after
skinning using the original unscaled character basis and fixed idle sole anchor.
Height participates in pose-cache invalidation even when the animation sample
does not change. The original bone-root motion is preserved separately.

## Recovered vertical arithmetic

The original normal unarmed path in `CPlayer::Process` damps its vertical motor
at `0x80041940`, applies thrust at `0x80041C7C..0x80041D5C`, then updates the
gravity-enable flag at `0x80041D5C..0x80041DE0`. At 60 Hz:

```
motor *= 0.75f
if state == 12:
    thrust_counter = (thrust_counter + 1) & 255
    if thrust_counter <= 9:
        motor = min(motor + 0.57f, 3.65f)
gravity = 0 if motor > 0.1f else max(gravity - 0.3f, -5.0f)
```

The byte counter is at player + `0xB3F0`; motor is + `0xB31C`; gravity Y is
+ `0xB310`. `StartNewAnim` resets the motor and counter at `0x80035D1C` and
`0x80035D48`. The native also resets them on jump -> fall / contact -> landing.
`DetermineGravity` at `0x800431A0` zeros gravity for flag `0x10`; otherwise
`UpdateGravityVector` at `0x8002C174` adds global gravity and clamps it.
The original initializer at `0x800302D4` computes global gravity as
`(60 / FPS) * -0.3f` at `0x801A5C20`. These are executed in the verifier.

The native flat-floor adapter adds `motor + gravity` to height each simulation
tick, clamps contact to Y=0 and clears vertical state on landing. The observed
preview trajectory peaks at 20.163734 world units and contacts the floor on its
31st physics tick after the initial takeoff pose. This is evidence for this
adapter, **not verification of the complete original collision path**.
Horizontal keyboard displacement in jump/fall uses the original 0.7 factor
from `0x8003AD68..0x8003ADA0`; ground movement retains its existing speed caps.

Full original TEC collision/acceleration, elevated counters/platforms,
carried-object variants, damage/combat, AI and props remain pending. The
current rendered-floor guard also restricts horizontal movement in the air.

## Verification

`tools/verify_player_jump.py` compares 30 original input transitions and 223
vertical arithmetic cases, including thrust boundaries, byte wrap, gravity
gate/clamp boundaries, seeded inputs and a stateful normal flight. All motor,
gravity and scalar displacement comparisons match exactly as float32.
Scalar displacement here is the sum of the verified motor/gravity fields;
the complete original collision solver is outside this verifier.

216 native integration checks cover both characters, held/edge/rejected input,
takeoff/landing, default jump -> fall / fall-loop / landing -> idle clocks,
pause, focus, reset, switching, 60/120 Hz timing, airborne horizontal speed and
skin translation with an unchanged fall pose. Three real Win32 routes test
Space and WM_TIMER in Tom's kitchen, Jerry's kitchen and Quick Game, including
ignored repeated toggle/jump keys, focus clearing and stable buffered redraws.

```powershell
build/pc/wotw_core.exe --player-jump-test game/assets/files
build/pc/wotw_core.exe --player-jump-window-test game/assets/files build/research/player-jump-window-test.png
build/pc/wotw_core.exe --player-jerry-jump-window-test game/assets/files build/research/player-jerry-jump-window-test.png
build/pc/wotw_core.exe --quick-jump-window-test game/assets/files build/research/quick-jump-window-test.png
```

`--export-player-jump ROOT character,seconds OUTPUT.png` exports a deterministic
native jump frame at 60 Hz; character 0 is Tom, 1 is Jerry, time is 0..3 seconds.
It holds Space after takeoff to exercise the lack of automatic repeated jumps.
Both actors use the same camera and original sizes.

`build/pc/player-jump-verification.json` binds to the executable, DOL,
implementation/verifier sources and original map/character assets. It is
required by the regression runner and supplies `native_player_jump` in the
research summary. `build/research/player-jump-full-run.log` and
`build/research/player-jump-all-clips.log` record the current full checks.

## Build and verification status

On 2026-10-14 the user changed the Windows Smart App Control setting, clearing
the earlier WinError 4551 signing-policy block. The same corrected executable
now builds and runs successfully, SHA-256
`c6464c16072caf33b95a3d0074faf367748c644d9bac6d72e79f421ac3822fe6`.
No security policy was changed by the build or verification tools.

The native self-test, including no-argument launch, and focused jump suite pass:
30 original transitions, 223 vertical cases with zero error, 216 native checks
and all three Win32 routes. The successful build manifest clears the launcher's
earlier blocked-build message. The full regression and fresh all-clip comparison
both passed for this executable. `build/research/summary.json` records status
`passed` and the same executable hash. The two run logs listed above contain
the complete output.

The fresh animation comparison checks all 180 clips, 355,872 original joint
matrices, 540 native poses and 1,845,606 vertex/time comparisons, with maximum
position error 0.00001018 world units. The original size ratio remains 1.840918.
The locomotion suite passes its 982 native control checks and original input,
speed and animation-clock comparisons; the jump suite passes all 216 native
checks and 223 original vertical cases. Quick Game presentation/input and
the remaining menu, asset, renderer and recovered-routine suites also pass.

The native preview is `build/research/tom-jerry-jump.gif`. It uses the shared
camera and original character sizes. All 60 frames were re-exported from the
corrected executable. Pixel differences remain inside the characters' bounds
`(542,177)..(644,380)`; the surrounding kitchen pixels stay unchanged. The
evidence is in `build/research/player-jump-preview-verification.json`.
The earlier focused report remains
archived under `build/research/player-jump-before-launch-fix/` and does not
certify this executable. The build driver distinguishes compilation from a
successful native self-test so later build failures cannot retain a passing
manifest.

DolphinTool's `extract -h` also now exits successfully (0), recorded in
`build/research/dolphin-extract-help-after-policy-change.log`. This confirms the
tool can execute; the current regression uses the already verified extracted
assets and does not claim fresh disc extraction or compressed-image validation.
