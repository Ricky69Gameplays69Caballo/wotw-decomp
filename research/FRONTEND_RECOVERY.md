# Original frontend, audio and OSD recovery

Updated 2026-10-17. Active scope: original GTJE5L revision 0 behavior in this
decompilation workspace. The primary Windows PC-port checkout is untouched.

## Completed batches 01–09

`research/frontend_candidates.cpp` contains 176 independently tested original
functions covering 58,300 bytes in the current DOL inventory:

- Batch 01: event-handle validity, release/stop requests, owned driver-record
  cleanup, pause state, volume conversion, speaker mode and bank-instance update.
- Batch 02: registry initialization/disposal, event timers and retrigger state,
  free-instance lookup, bank destruction, default event parameters, instance
  construction, reference-counted handle assignment, driver-bank callbacks,
  listener position/velocity, registry insertion, frontend resource loading,
  language-specific loading artwork, background selection and frontend shutdown.
- Batch 03: menu selection/dispatch, frontend construction and rendering setup,
  loading-progress drawing, event lookup, audio-driver update, voice creation and
  spatial/pitch/gain changes, berserk-meter animation/notification, grab-timer
  layers and projected bomb-timer text.
- Batch 04: level/character sound-bank filenames and duplicate-character filtering,
  music refresh and camera listener updates, HUD events/pause entry, HUD reset,
  screen fades, fixed-player health/berserk/grab/bomb HUD variants, HUD rendering
  dispatch, localized pause pages and text sizing, forward/backward level selection,
  menu destruction, attract/demo roster presets and frontend screen transitions.
- Batch 05: the five separated menu helpers, both animated head-icon renderers,
  both health-bar renderers, weapon-power overlays and their fixed-player variant,
  fixed-player head/background/skin drawing, static berserk/life HUD elements,
  pause navigation/volume/confirmation handling, full frontend screen construction,
  and the results-screen countdown/input flow.
- Batch 06: sound-bank instance initialization, complete bouncing HUD text,
  sprite defaults/shader selection/drawing/size calculation, transition setup,
  reset and fused interpolation, base-control/bitmap construction and destruction.
- Batch 07: bitmap resource setup/render gating, label construction/destruction,
  special-label setup/color/render dispatch, 20-sprite sparkle construction,
  drawing, alpha oscillation/angle randomization and scaling, paired-label setup,
  reset/content/drawing, rotated sprite drawing and six-sprite control setup.
  Random-number fixtures exercise repeated zero retries and both step signs.
  Alpha fixtures exercise unsigned wrap, zero and the 127/128 limits.
- Batch 08: six-sprite resource mode switching, option-control construction/reset,
  all option-kind/choice mappings, option decrement/increment/application,
  character-control construction, eleven-sprite/sparkle scaling, forward/backward
  unlocked-character cycling with special restrictions, highlight alpha selection,
  character-control state changes and level-control construction.
  Tests cover all 256 option-kind bytes, option counters/counts at byte limits,
  locked-character skipping, character-ring wrap and shared color pointers.
- Batch 09: level preview geometry lookup/alpha setup,
  preview initialization and signed vertex-height adjustment, immediate/animated
  sky selection, and the complete pause-highlight animation at `0x800627FC`.
  Preview tests include empty, multiple and overlapping vertex groups and signed
  shifts at integer limits. Highlight tests cover every state, terminal tick,
  byte wrap, direction flag and selected-width variants.
  The remaining twelve functions recover frontend state accessors, cheat-code
  recognition/dispatch, campaign level/opponent/availability/unlock getters,
  campaign progression updates, costume lookup/unlock, roster unlock and save-record
  reset. Tests include duplicate cheat matches (last match wins), suppressed
  progression modes, final-stage unlocks, costume-list duplicates/count limits,
  invalid costume-map returns and byte-stage wrap/clamp.
- Batch 10: costume ID mapping with owned-costume
  fallback, costume unlock/reset records and the full four-controller cheat-entry
  input loop. Tests exercise character/costume combinations, locked mappings,
  all simultaneous face-button combinations, byte-index wrap, menu callbacks
  with signed object adjustments, cancellation and multi-controller timer/reset
  transitions. Seven further routines cover cheat-code drawing, four-sprite title
  resource setup/rendering, title alpha/clock transitions, credits menu setup,
  credits state initialization and credits timeout/controller handling. The credits renderer and main-menu constructor/setup/controller-presence
  routines are also recovered. The full main-menu input handler and the adjacent bitmap/label screen setup
  complete this batch. Mode tests cover all seven choices, all four controllers,
  controller availability, blocked input, navigation-plus-confirm in one frame
  and the 30-second attract-mode transition.

- Batch 11: language-selection input/render dispatch/initial cursor, three-label
  screen setup and timeout, level-preview entry/setup, winner label selection,
  controller masks, progression-dependent costume selection, four localization
  accessors/reset routines, and frontend/generic/commentary sound triggers.
  Tests include all 256 stored language bytes, invalid-language fallback, all
  controller slots, simultaneous navigation buttons, menu callback rebinding,
  replay/winner states, bank IDs, null/non-null sound handles and release effects.
  Localization semantics already existed in `src/Main/APP_Text.cpp`; this batch
  adds independent original-code verification and module/inventory integration.

Original `func_8007BD64`/`func_8007C9E4` arguments are PSH and PSK filenames,
not a raw data pointer and byte length. Bank-loading callers establish this usage.

The original loading screen selects `LOAD_<language>R.RAW` or
`LOAD_<language>B.RAW` using the existing game flag at `0x801A5BFC`. Its background
loader replaces the final three extension bytes with `PS2` before texture loading.

One real secondary function entry was discovered at `0x800143A8`, following the
return at `0x800143A4`. It reads the indexed menu slot. Its assembly symbol is now
explicit, splitting the former 136-byte span into 124 and 12 bytes. The inventory
therefore has 2,310 functions instead of 2,309; total code bytes did not increase.
No assembly instructions or original DOL bytes were changed. Batch 04 similarly
separates five additional entries at `0x80014024`, `0x80014064`, `0x800141C8`,
`0x80015D80` and `0x80015DC0`. At the 64-function checkpoint they were unrecovered;
batch 05 now tests them individually. The destructor and roster initializer still
retain their accurate 96-byte and 748-byte sizes. Other agents
also refine function boundaries, so the whole-repository function count can change.

## Verification and build

Run from this decompilation repository with the configured Python interpreter:

```powershell
$taskConfig = Get-Content tools/local/research-config.json -Raw | ConvertFrom-Json
& $taskConfig.python tools/verify_player.py --frontend-only
& $taskConfig.python tools/build_original.py
& $taskConfig.python tools/build_full_game_inventory.py
```

The normal `tools/verify_player.py` invocation also runs this suite. The latest run
passed frontend and engine suites, but the concurrently expanded player/environment
suite reported a `func_8007087C` RAM mismatch at `0x8173D1E3`. This module's tests
remain independent. Consult `build/research/player-frontend-verification.log` before
claiming the shared verification command passes in full.

Frontend verification rebuilds its actual C++ source with the required freestanding
Zig PPC flags, then links using `research/player.ld`. It validates the original DOL
SHA-1 `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`. The current module report is
`build/research/frontend-verification.json`:

- 176 functions; 15,878 original/candidate calls.
- Zero differences in defined return values, preserved ABI registers, observable
  non-stack RAM and ordered service calls.
- 305,249 RAM bytes and 68,646 boundary-service calls compared across the cases.
- Negative controls deliberately corrupt executable code. The checker must reject
  wrong returns, RAM writes, nonvolatile GPR preservation and missing service calls.
- Report includes source hashes, ELF hash, exact build commands and per-function
  case counts. Source changes during a run invalidate it. The inventory refuses
  stale frontend source or ELF evidence.
- A checked executable-memory guard rejects fixture and CPU writes into original
  or candidate code. This guard is also exercised deliberately during verification.

The standalone harness `tools/verify_frontend_decomp.py` executes original target
instructions without patching them. Declared external services receive the same
controlled responses on both machines. Tests compare vector/color/string payloads,
float arguments, callback ordering and variadic-call flags where relevant. Selected
functions used as boundaries are also tested individually with their original body
executing. Internal candidate helpers such as driver status and record destruction
also execute in the earlier callers. The fixtures include callback mutations that
require the original code to reload flags, pointers or global values after a call.

Batch 04 adds stateful music updates across consecutive frames, level wraparound
and unlock filtering, multiple roster/player counts, pause width clamp boundaries,
and HUD state transitions. The original `fmadds` operations use a small explicit
PPC arithmetic primitive because generic freestanding Zig lowers `__builtin_fmaf`
to an unavailable library call. All other arithmetic keeps explicit float rounding
and the required `-ffp-contract=off` flag. This primitive is not an assembly-function
fallback; the recovered control flow remains readable C++.

Batch 05 found and fixed a fixture-address overlap with candidate code in the older
screen-transition tests. Those fixtures now live below `0x81400000`; allocation-heavy
screen tests use a separate `0x81500000` pool. The complete 80-function suite was
rerun after the fix, not merely the new tests. Do not reuse the earlier fixture map.

The original results renderer stores the address of its local color array in
`self+0x18`. Its public `func_8005E70C` entry therefore uses a nine-instruction ABI
bridge reserving the original caller-relative stack slot. All results logic is in
readable C++ `frontend_results_body`. This preserves the actual escaped pointer bits
as well as the color values read by print calls; no object RAM field is excluded to
make the comparison pass. The bridge's separate frame prevents its color storage
from overlapping the C++ body's private stack frame. This is original-PPC recovery,
not a portable host-stack implementation for the separate PC port.

These are behavioral comparisons on the tested inputs, not a proof over every
possible input or an instruction-matching claim. Compiler-private stack contents,
volatile scratch registers and instruction scheduling can differ. External audio,
graphics, allocation and OS services are not proven by these boundary tests.

`tools/build_original.py` compiles this module alongside the other recovered modules
and links `original_recovered_all.o`. This passes with the 176-function frontend
module. Earlier concurrent renderer duplicates and environment declaration conflicts
were resolved by the other work; the combined build uses `WOTW_ENGINE_MODULE` for
the intended renderer ownership. Preserve that integration. The build harness
invalidates old success evidence on entry and records failures or source changes.
See `build/research/frontend-shared-build.log` and the original-build manifest.

The 48-function frontend checkpoint is preserved independently in
`build/research/frontend-snapshots/09cb5b9493e2e72b/`, including the tested source,
linker script, verifier, ELF, object and hash manifest. It does not include the DOL.
The 64-function checkpoint is in
`build/research/frontend-snapshots/7258623392140f8e/`; it also includes the batch-04
tests and the assembly labels used to account for secondary function boundaries.

This is a relocatable PPC object collection;
success does not mean the whole game links to a bootable DOL, has zero unresolved
external dependencies, or matches the original executable. Matching and the full
original binary build remain unfinished. These changes do not add native PC runtime
behavior until the recovered logic is adapted and integrated by the port work.

## Continuation

Continue in 16-function batches in this module. Keep the primary port read-only.
Other agents are editing player, engine, environment, shared linker symbols and
inventory/build tooling. Preserve their changes and confirm this module remains
registered before saving a milestone. Reverify when shared `player.ld` changes;
an old report must not be counted merely because it once passed.

Priorities now include remaining menu/widget code and larger menu renderers,
and a broader audit of CAudio/save/frontend helpers still housed in player recovery.
Preserve original floating-point operation order and unsigned-wrap rules. Batch 06
sprite/control tests live in `tools/verify_frontend_batch06.py`; its bank/bouncing
tests live in the main verifier. Batch 07 tests are in
`tools/verify_frontend_batch07.py`; batch 08 is in `tools/verify_frontend_batch08.py`.
The complete batch-09 tests are in `tools/verify_frontend_batch09.py`.
The complete batch-10 tests are in `tools/verify_frontend_batch10.py`.
Include each new test module in
the proof's source hashes. Continue the next full 16-function increment.

Two previously deferred investigations are now recovered and independently tested:

- `func_8007C404`: the original instance constructor copies two uninitialized
  stack-template words (`+0x38` and `+0x40`) into each instance. A 0x70-byte ABI
  bridge exposes the original template to the readable C++ body. Twelve cases seed
  the untouched words with distinct raw patterns, including NaN-like bits; all
  128 instance records and the preserved header word are compared. Allocations
  use separate safe blocks. The final free-slot lookup and bank setup are explicit
  service boundaries, with return values and ordered arguments checked.
- `ProcessBouncingText__4COSD`: original code temporarily stores a pointer to its
  local color array in the OSD object. A 0x50-byte ABI bridge preserves the exact
  caller-relative pointer bits. Tests compare the live colors at print calls and
  raw post-return object field, without excluding any object RAM. Coverage includes
  pause-mask bits, ring advancement, byte-counter wrap, bounce/clamp branches,
  one/two/absent strings and seeded randomized coordinates/velocities/angles.
  Trigonometric and text rendering calls remain explicit checked boundaries.
  The legacy player draft is suppressed only for combined frontend-module builds.

`build/research/frontend-batch-01-original.asm`, `frontend-batch-02-original.asm`
and `frontend-batch-03-original.asm` contain working disassembly notes. The latter
also contains investigated functions that were not selected or verified. The JSON
report, not presence in those notes, is the authoritative list of verified symbols.

Batch 07 adds assembly entry labels at `0x80010EDC`, `0x80011460`,
`0x80011464` and `0x800114A8`. These separate complete functions previously
grouped into larger spans. The 108 instruction words across both affected spans
were checked against the original DOL and remain identical. The standalone
return at `0x80011460` is indexed but is not counted in this recovered batch.

Batch 08 adds true function entry labels at `0x8001170C`, `0x80011DD4`
and `0x80012210`, separating constructor bodies from adjacent setup/render
functions. All 199 instruction words across the affected spans were compared
with the DOL and are unchanged. These labels add three inventory entries without
adding code bytes. Larger label/option/character/level renderers remain unfinished.

Batch 09 adds the original entry at `0x8001609C` after the cheat-code routine.
The recovered cheat handler covers its actual 328 bytes; the adjacent larger
frontend input routine remains assembly fallback. All 82 instruction words in
the separated cheat-code span were checked against the DOL without changes.

The font-color boundary now models the actual setter at `0x8000AF7C`: it
stores the caller color pointer at font+0x924. Both special-label drawing and
cheat-entry drawing preserve the exact original caller-relative color address
with small stack bridges. The verifier compares raw retained font pointers and
live pointed-to colors, rather than treating this setter as a trace-only call.
Font flag and scale boundaries also perform their original writes. All 176
functions were rerun under this strengthened service contract.

Credits drawing preserves the original stack-color pointer in `self+0x1B8`
using the 0x70-byte frame and color at frame+8. Tests compare its live color,
line spacing, text, floating-point arguments and variadic flag at each draw.
Coverage includes negative/zero time, fractional scrolling, headings, neighboring
blank lines and the end of the 283-line credit table. Main-menu tests cover
controller presence, network state, language-dependent scale and reloaded virtual
tables after callbacks. The shared base constructor remains real original code
in earlier integrated constructor tests; only the new isolated derived-constructor
comparison substitutes its explicitly recorded service boundary.

Batch 11 tests are in `tools/verify_frontend_batch11.py`. The four original
localization entries at 0x80010040..0x80010098 were absent from the assembly
inventory; `asm/frontend_localization_entries.s` indexes their 92 original bytes
with DOL-derived instruction words. The new menu entry labels split existing
spans without changing original instructions. Legacy player audio wrappers are
retained for standalone builds and suppressed with WOTW_FRONTEND_MODULE for
combined builds. The StartGenericSound linker fallback uses PROVIDE so the
compiled candidate can override it during verification.

Batch 11 final gates: all 176 module functions pass 15,878 comparisons; the
combined relocatable build succeeds. The full shared runner still fails in the
player/environment suite (latest error: KeyError: 'func_800795E8'; Failed verification suites: player/environment).
The frontend suite passes independently and in that full run. All 673 instruction
words across the added localization entries and split menu spans were compared
with the pristine DOL. Batch 11 is complete; no full-game completion is claimed.
