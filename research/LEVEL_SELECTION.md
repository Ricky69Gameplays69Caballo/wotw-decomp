# Native Quick Game arena selection

Valid Start input now opens an arena picker using original unlock data,
localized captions, portraits and lettering over the blue background. The
default save state permits the Kitchen and Beach; other captions are dimmed.

Launch `QuickGame.cmd`, select players, and press Space. Arrows choose an arena,
Enter/A confirms, and B returns to player selection. Returning restores original
slot choices after team packing. Confirmation reaches the original loading
destination and now opens the corresponding native 3D preview for all 13 arenas.
U toggles a temporary developer unlock, including the two CPU-restricted arenas;
turning it off restores the default rules. Backspace exits a map to the picker.
Full match simulation, fighting and audio playback remain unfinished. See
[MAPS_INTEGRATION.md](MAPS_INTEGRATION.md).

## Original logic and supported domain

Destination 16 is the level selector, identified through frontend construction
and vtable `0x80190e18`. Quick Game Start returns 16 when frontend `+0x5d0` is
zero; the nonzero tournament path returns 12. This continuation supports mode
byte `+0x5be == 4` with tournament flag zero.

| Original routine | Address | Native continuation |
| --- | --- | --- |
| Entry | `0x80017cf4` | Footer, initial restriction, controller mask and reset gate |
| Next arena | `0x80013974` | Forward unlock scan and transition request |
| Previous arena | `0x80013c78` | Backward unlock scan and transition request |
| Process | `0x80018234` | Packed roster ownership, held input, Back and confirmation |

The scans wrap over 13 arenas, skip locked entries, and exclude arenas 10 and
12 if any packed member is CPU-controlled. Entry's initial restriction checks
only the first two group leaders; that distinction is preserved. A single
eligible arena selects itself without requesting a transition. Busy transitions
block further cycles. The original scans forever when no arena is eligible;
the native API rejects that request atomically.

Entry gathers controller-owner bits from all packed human members. Process
skips CPUs, queries both held directions in original order, prioritizes Back
over confirmation, and returns the recorded previous screen or loading
destination 22. Combined direction/confirmation/back input preserves the
original order, and frontend fade/busy state gates input.

`port/level_selection.cpp` runs as ordinary native C++. Its protocol serializes
1,652 bytes of frontend data, unlock flags, pad-query results and selection
fields. Invalid owners/rosters and unsupported progression/tournament states
are rejected.

## Geometry and presentation boundaries

The original widget uses `LEVEL.gmf` meshes. The native general geometry parser
and original 3D carousel are not implemented here. The static card meshes are
now exported through the original geometry reader and composed natively; see
[LEVEL_ART.md](LEVEL_ART.md). Original initialization at `0x80018038` executes with
geometry binding intercepted. Entry's geometry reset, the linked animation
walker, and the geometry/sky/audio portion of a transition remain boundaries.
The original scans and pending-index/transition/direction stores execute in the
oracle. Controller and sound operations remain platform boundaries.

The PC screen in `port/quick_screen.cpp` shows the wide original illustrated
card and title over the blue background, with corner B BACK/A SELECT prompts.
Right/Down selects forward and Left/Up backward. Its
`complete_pc_level_transition` commits the requested arena immediately; this
is PC presentation behavior, not a reconstructed original 3D transition.
Pending match data retains the original arena index for the future loader.

`tools/trace_level_selection.py` exports ignored `GFX/FE/level_rules.bin` from
the original default save initializer and checks the 13 title-geometry tokens.
The PC caption table maps them to existing localized names 160..172. The adapter
validates the header, count, boolean unlock fields and string IDs. No original
executable or emulator is needed at runtime.

## Verification

`tools/verify_level_selection.py` passes 21,331 original/native state and ordered
effect comparisons: all 8,191 nonempty unlock masks, single-target scans,
1,792 packed-roster cases, CPU membership, owner mapping, combined input, busy
states and 512 stateful steps. Complete object/frontend/rule canaries and
unmodeled global/object writes are checked. Seven invalid/nonterminating
requests preserve their packet. The 3D transition body is excluded from the count.

`tools/verify_quick_screen.py` separately checks keyboard flow through player
selection, arena cycling, confirmation, dismissal and Back. It renders arena
captions in six languages and retains the buffered repaint/resize checks.
Character/lightning/costume restoration is exercised in the grouped UI case;
the preceding original/native Quick match suite covers the restore logic.

Ignored evidence is in `build/pc/level-selection-verification.json`,
`build/research/level-selection-focused.log`,
`build/research/level-selection-full-run.log`, and
`build/research/quick-game-blue.png.levels.png`.

## Windows build recovery

Code Integrity event 3077 rejected a later optional window-test build
(`0f387dd08e7cb0e0d3f18f928706f392fb75d14b3251ec4e8731972417f39219`)
under `VerifiedAndReputableDesktop` signing/reputation policy. No security or
policy settings were changed. The three affected native files were restored to
the last working arena-picker source version, with hashes checked against its
successful manifest, and the rebuilt executable ran successfully. Later source
snapshots and the rejection record remain in ignored
`build/research/arena-window-recovery/`. The active version retains arena
selection and its integrated keyboard tests; the extra standalone arena-window
test command is absent. The current executable hash is in `build/pc/build.json`.

Next targets are destination 22's loading path, GMF2 geometry/material decoding,
character animation and match simulation. Progression and tournament selection
can be extended separately from this Quick Game path.

Updated 2026-10-13: Kitchen confirmation now adapts destination 22 to a native
3D room view using the original main and healthy scene meshes. Camera controls
and B-return are integrated, with separate rendering/window checks. This does
not reconstruct the complete original match loader, environment simulation,
collision or combat; see [KITCHEN_MAP.md](KITCHEN_MAP.md).

The completed full runner passed with executable SHA-256
`14882d41f0e404a29415daf594a742bc38914f5f63384f310dfe5c1f9e651193`.
`build/research/summary.json` now includes `native_level_selection` and the
arena flow in `native_quick_screen`. Updated 2026-10-13: the adapter still uses
separate frontend copies but copies the selected arena back when restoring
players, preserving it across Back/Start. General persistent frontend state and
original fades remain future integration work.
