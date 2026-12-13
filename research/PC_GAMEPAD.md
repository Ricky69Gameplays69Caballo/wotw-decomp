# Basic PC controller input

One active XInput-compatible controller now works alongside the keyboard.
Choose a level in Quick Game; the first arena movement/action enters actor
controls automatically. Release held controls after loading, reconnecting or
returning focus before issuing another action.

| Controller | Menus | Arena |
| --- | --- | --- |
| Left stick / D-pad | Move cursor | Move actor |
| A | Select/cycle forward | Jump; release/press again for air jump |
| X | Cycle backward | Punch; fresh timed taps chain punches |
| B | Back | Belly flop after air jump |
| Y | — | Berserk when ready |
| Start | Continue to level selection | Pause/resume |
| LB | — | Switch Tom/Jerry |
| RB | — | Actor controls/animation browser |
| LT | — | Hold to walk |
| Back/View | Back | Return to level selection in Quick Game |

In Pause, directions choose, A confirms and B/Start resumes. In the arena
animation browser, B retains its existing back behavior. Keyboard G remains a
developer refill and U unlocks all maps temporarily. These are PC bindings,
not original GameCube button labels.

## Implementation and limits

The adapter loads a system XInput DLL and selects the first available index,
retaining it until disconnect. Device/API absence is nonfatal. State/masks/axes
follow Microsoft's [XInputGetState](https://learn.microsoft.com/en-us/windows/win32/api/xinput/nf-xinput-xinputgetstate)
and [XINPUT_GAMEPAD](https://learn.microsoft.com/en-us/windows/win32/api/xinput/ns-xinput-xinput_gamepad)
definitions. This is PC code, not recovered console pad polling.

Stick axes use digital directions after a 12000 threshold; LT above 30 walks.
Analogue magnitude, remapping, configurable dead zones, generic DirectInput or
native non-XInput devices, rumble and simultaneous multiplayer remain unfinished.
Only the preview's selected actor is controlled; no CPU opponent is added.

Connection/focus/mode changes require neutral; menu navigation repeats after
300 ms, then every 100 ms. Actions require fresh presses. Keyboard/controller
holds are merged, so releasing one retains the other. Focus loss clears both;
disconnect clears the controller. Callbacks are local to this process; input is
never sent to other apps. Captures disable live polling and inject test states.

## Verification

`tools/verify_gamepad.py --native-exe build/pc/wotw_core.exe` covers 28 adapter
checks for mapping, repeat, threshold, rearming, focus/disconnect and source
merging. Two real Win32 tests verify actual jump/air-jump/flop, movement, third
punch, Pause/Restart, keyboard/controller mixing and focus/disconnect cleanup.
Quick Game also checks menu/level entry and Return. Windows pass redraw/resize
checks and close after capture. Reports bind source, executable and screenshots.

No physical XInput controller was connected during this increment's checks.
Synthetic input and real window routes passed; physical gameplay is not claimed.
