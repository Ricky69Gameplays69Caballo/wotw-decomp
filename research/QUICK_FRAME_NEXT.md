# Original Quick entry and rendering targets

These notes record original-only instruction traces and static analysis from
the GTJE5L DOL with SHA1 `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`.
They identify work after [QUICK_CHARACTERS.md](QUICK_CHARACTERS.md).
They do not establish an additional native implementation or a native rendering
comparison. The animation/update work is tracked separately.

## Costume rendering and cache behavior

`0x80011f2c..0x8001210c` is the costume control's render method. The object
contains two distinct sprite arrays:

| Object location | Role |
| --- | --- |
| `+0x74 + index*0x2c`, five entries | Selectable costume artwork |
| `+0x150` | Embedded animation object |
| `+0x264 + index*0x2c`, twenty entries | Embedded animation sprites |
| `+0x714` | Shared costume-artwork color, initialized to `(128,128,128,127)` |
| `+0x738/+0x739/+0x73a` | Slot, cached character, selected costume index |
| `+0x724/+0x728/+0x72c/+0x730/+0x734/+0x73c` | Phase enabled, costume scale, animation scale, step, phase count, request flag |

Constructor `0x80011d70` initializes the five artwork sprites and the embedded
animation. Initialization `0x80011e6c` binds the five sprites to frontend
`+0x468`, assigns their color pointers, records the slot/cache and invokes the
virtual reset. The previously recovered twenty-sprite reset does not model
the five separate artwork sprites.

The render method reads the cached character. It does **not** refresh it from
frontend choices, and it does **not** clear the request flag. Consequently the
previously verified character-handler sequence can leave the costume control's
cache referring to the old character even after rendering. This ordering must
remain explicit in a native continuation.

The render method performs the following sequence:

1. Return when visibility at `+0x44` is zero. Also return when the **static**
   costume record at `0x80173715 + cached_character*6` has count one and the
   request flag is zero. This test does not use the mutable runtime count.
2. When phase at `+0x724` is nonzero, add step `+0x730` to costume scale
   `+0x728`, update animation scale with single-precision fused multiply/add
   `step*0.35 + animation_scale`, and increment `+0x734`. A signed count above
   twenty resets it to zero and negates the step. Otherwise set costume scale
   to `0.75`, animation scale to `0.35`, and the count to zero; preserve step.
3. A nonzero request flag overrides animation scale to `0.55`.
4. Scale all twenty embedded sprites through `0x80011284`, then copy the
   control's `+0x3c/+0x40` position into embedded animation `+0x3c/+0x40`.
5. Render embedded animation with `0x80011094` when the request flag is zero
   or selection at `+0x4c` is nonzero.
6. Set the selected artwork sprite's position from the control, look up its
   runtime costume ID at `0x801a5b48 + cached_character*6 + selected_index`,
   and convert that ID to a shader-table index with `0x8001210c`.
7. Resolve the selected shader through `0x800100cc`, which also recalculates
   its dimensions using its existing scales. Apply costume scale to both axes
   through `0x8001034c`, which recalculates dimensions a second time, then
   submit it through `0x80010108`.

The two dimension recalculations in step 7 are separate observable operations;
combining them would remove the original query ordering. The sprite draw helper
uses its stored normalized width/height and half sizes to calculate centered
edges, then calls `0x800b44ec` with file, shader, color pointer and four edges.

## Costume shader identities

Shader names are nine five-byte records at `0x801736e8`. The final two entries
are the same name, so table index and resolved shader identity differ.
The original GMF reader measures every distinct name below as 64 by 64 pixels
in `GFX/FE/FE.gmf`.

| Table index | Shader name |
| --- | --- |
| 0 | COBA |
| 1 | COBE |
| 2 | COCA |
| 3 | COHE |
| 4 | CONO |
| 5 | COSC |
| 6 | COSH |
| 7 | COWE |
| 8 | COWE |

`0x8001210c..0x80012210` is a pure switch over cached character and the
**runtime costume ID**. Its default output is table index 4 (`CONO`).
Nondefault mappings are:

| Cached character | Runtime ID to table index |
| --- | --- |
| 0 | `1→7`, `2→6`, `3→1`, `4→0` |
| 1 | `1→1`, `2→2`, `3→6`, `4→0` |
| 2 | `1→7`, `2→3` |
| 3 | `1→5`, `2→1` |
| 4 | `1→8`, `2→0` |
| 5 | `1→2`, `2→7` |
| 6..10 | Default index 4 for all IDs |

This was checked by executing the original helper for eleven characters and
nine ID inputs. Its full switch can later be compared against a native helper.

Five original-only render smoke traces, with actual image dimension calculation
and draw submission captured as a platform boundary, show:

| Cached character | Request | Selected | Submitted sprites |
| --- | --- | --- | --- |
| 0 | 1 | 0 | 1 |
| 0 | 0 | 0 | 21 |
| 6 | 0 | 0 | 0 |
| 6 | 1 | 0 | 1 |
| 6 | 1 | 1 | 21 |

Each trace preserved both the cached character and request flag. The frontend
character was deliberately 1 while the cache was 0 or 6. Complete object
canaries remained intact. These are original behavior observations, not a new
native test count.

## Original Quick entry

`0x8001d9c4..0x8001dc60` first calls language geometry reset
`0x8001d72c..0x8001d9c4`. That helper resets thirteen writable geometry floats
at `0x80173d40..0x80173d70` and applies language-specific overrides based on
`0x8001006c`. The main entry sets label heights through `0x80010e74`, which
writes height at `+0x74` and sets scale at `+0x78` to 1. It also directly
places labels and related controls using the geometry values.

The original constructor/initialization fixture was reset and this entry was
executed for each language 0..5. It made no pad-connection queries; object
canaries remained intact. Language 0 reproduced the initialized object
exactly. Relative to that language-0 object, languages 1..5 changed 14, 26,
33, 60 and 26 bytes respectively. An eventual native entry test must compare
the writable geometry globals as well as the complete object and must start
with varied label scales to prove the reset to 1.

## Complete render dispatch dependencies

Quick render `0x8001ec98..0x8001ecd8` calls linked rendering walker
`0x800143b4..0x80014408`, then calls modal renderer `0x8001f698` when reason
`+0x6454` is nonzero. The walker traverses the actual `+0x10` head and `+0x68`
links, invoking each node's virtual render pair at vtable `+0x10/+0x14`.
All 51 original initialized nodes have a zero this-pointer adjustment:

| Render entry | Kind | Nodes |
| --- | --- | --- |
| `0x80010740` | Images, including teams and cursor markers | 8 |
| `0x80010edc` | Buttons | 10 |
| `0x800124f8` | Character portraits | 4 |
| `0x800118a8` | Widgets for frontend `+0x564` | 4 |
| `0x80011f2c` | Costume controls | 4 |
| `0x8001085c` | Labels | 21 |

The modal maps reasons 1..7 to localized IDs 206..212, with ID 145 as the
second text line. It copies strings through `0x80082ad4`, changes font state
through `0x8000af7c/0x8000af6c/0x8000af74`, submits a colored panel at
`0x800b44ec`, then draws the two strings through `0x8000b91c`. The native font
and label work provides reusable lower-level components; this specific modal
and its persistent font-state changes still require original comparisons.

Concrete next targets are original entry and its language globals, costume
shader mapping and the five artwork records, the remaining portrait/value
render methods, then the linked render traversal and reason modal. Full Quick
rendering should be connected to the interactive PC screen only after these
dependencies and its native state/layout are recovered.

Ignored local evidence generated for this research is in
`build/research/quick-entry-next-trace.json`,
`costume-shader-next-trace.json`, `costume-render-next-trace.json`, and the
`*-next.dump` disassemblies. No original binary or asset was added to tracked
source files.

## Bounded native sine continuation

`port/quick_sine.cpp` reconstructs original sine `0x800814ec`, cosine kernel
`0x800815c8`, sine kernel `0x800816b4`, and the small/medium paths of reducer
`0x80081760`. It preserves the exact single-precision coefficient words,
separate rounded arithmetic, fused multiply/add/subtract, quadrant selection
and cancellation refinements. It does not call the host sine implementation.

The checked API `quick_sine(angle, result)` supports finite magnitudes through
float word `0x43490f80` (about 201.06 radians). This covers the normal portrait
angle computation from phases 0..360 degrees. Outside that domain, including
infinities and NaNs, it returns false and preserves the result. The large
multiword reduction at `0x80081ab0` is not reconstructed.

A standalone x86 Windows build passed 23,506 exact original/native comparisons:
normal eighth-degree phases, randomized bit patterns and angles across the
supported domain, signed zero, subnormals, and neighborhoods around all major
kernel/reduction thresholds. Ten unsupported/nonfinite requests preserved the
sentinel result. The ignored report is
`build/research/quick-sine-native-test.json`; it records source hashes and the
comparison digest. Integrated portrait/frame verification and inclusion in
the combined research status remain the responsibility of the frame
continuation. These standalone checks do not establish complete rendering.
The integrated continuation now passes the tracked frame/sine/RNG verifier;
see [QUICK_FRAMES.md](QUICK_FRAMES.md). Full selection rendering remains pending.
