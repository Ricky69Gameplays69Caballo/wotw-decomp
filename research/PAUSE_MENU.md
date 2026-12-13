# Battle pause adapter

`port/pause_menu.cpp` provides the PC battle pause overlay and three choices:
Resume, Restart, and Select Level (Quick Game) or Exit Arena (standalone viewer).
The parent arena integration owns freezing simulation, releasing held/pending
inputs, restarting the actor state, and returning to the picker/closing a viewer.
The module never advances a clock, changes an actor, or owns the arena framebuffer.

The gold game font comes from the existing recovered font metrics and original
`GFX/SFX/FONT.gmf` atlases. The blue circular Tom/Jerry logo is original texture
`PAU1`, index 5 of `GFX/OSD/OSD.gmf`, decoded by the native texture reader. The
blue/gold panel composition, English menu text, keyboard input, and action flow
are new PC adapter code. They are not a matching decompilation of the original
pause menu/state machine. Original localization, audio options in battle, and
gamepad input remain further work.

## API and integration

`load_pause_menu(root, menu, error)` loads resources and leaves the menu closed.
`open_pause_menu(menu, return_to_picker)` resets selection to Resume. While open,
`pause_menu_key(menu, key, action)` consumes all keys; unknown gameplay keys have
`PauseAction::None`. Up/Down and W/S wrap over the three rows, Enter dispatches
the selected action, and P/Esc/B/Backspace resume. Any action closes the menu.
Callers suppress key autorepeat for opening/activation and route menu keys before
gameplay input or Escape's window-close fallback.

`render_pause_menu(menu, width, height, world_and_hud, output, error)` composes on
an immutable frozen arena/HUD source, without changing the menu. Repeated calls
with that source and no key event produce identical bytes. Source/output may
alias. The caller first redraws the frozen arena on each paint, then overlays;
reusing an already overlaid image as the next source would dim it again. Closed
menus copy the source verbatim. Rendering and resource-validation failures leave
the previous output unchanged. Coordinates scale/crop to the provided frame;
dimensions and buffers are bounded to 4096 by 4096 pixels.

## Validation

The isolated module/native command `--pause-menu-test ROOT` exercises 70 checks:
original font/logo loading, 24 repeat paints, source preservation and aliasing,
exact dim alpha outside the panel, visible selection changes, navigation wrap,
consuming gameplay keys, all resume shortcuts/actions, repeated Enter after
close, contextual Leave wording, small/non-widescreen crops, and atomic error
handling for bad dimensions, selection, logo, and font atlas.

`tools/verify_pause_menu.py --native-exe build/pc/wotw_core.exe` validates the
current build manifest, runs those checks, exports all six row/context states,
checks PNG CRCs/opaque pixels/exact corner alpha and repeat-image determinism,
rejects malformed command arguments, and tests missing/truncated real asset
copies plus a renamed PAU1 label. Installed asset hashes must remain unchanged.
The result is `build/pc/pause-menu-verification.json`, bound to the executable,
module sources, verifier, and four source assets.

For work before main integration, `--module-exe` permits an explicitly separate
helper and writes `build/research/pause/verification.json`; that report makes no
complete-build claim. Actor freezing, reset, picker return and real Win32 event
routing are checked by the parent integration tests, not falsely inferred from
the isolated compositor's tests.
