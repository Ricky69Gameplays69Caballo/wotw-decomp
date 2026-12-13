# Event-manager reconstruction

Target: GameCube `GTJE5L` revision 0, executable SHA-1
`a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`.

The four routines still implemented as assembly upstream have now been
reconstructed in C++ for isolated behavioral verification. The six existing
high-level routines are also covered by the new differential suite. All ten
routines remain subject to original-compiler instruction matching.

| Original symbol prefix | Address | Recovered behavior |
| --- | --- | --- |
| `__13CEventManager` | `0x800034A0` | Set frame to zero; clear handler occupancy and delayed queue flags; return `this` |
| `ResetClockAndQueues` | `0x800034E0` | Reset frame and delayed queue flags; keep handlers |
| `ResetAll` | `0x80003508` | Reset frame, delayed queue flags, and handler occupancy |
| `ResetEventHandlers` | `0x8000353C` | Clear 20 occupancy words; leave handler payloads intact |
| `ClearDelayedQueue` | `0x80003564` | Mark 10 queue slots free; leave queued payloads intact |
| `AttachEventHandler` | `0x8000358C` | Fill the first unused handler slot; silently drop if full |
| `PostEvent` | `0x80003604` | Visit handlers in slot order, invoking those whose mask contains every category bit |
| `AddDelayedEventToQueue` | `0x80003694` | Fill the first free queue slot with an absolute due frame; silently drop if full |
| `PostEventFrameDelayed` | `0x800036E8` | Add delay to current frame with 32-bit wrap; subtract 32,000 once if above 31,999 |
| `InformNewGameFrame` | `0x8000371C` | Advance clock; scan pending events in slot order; free a slot after callbacks return |

## Recovered object layout

| Offset | Size | Field |
| --- | ---: | --- |
| `0x000` | 4 | Current unsigned frame counter |
| `0x004` | 80 | 20 handler occupancy words; any nonzero value means used |
| `0x054` | 160 | 20 `{mask, callback}` records, eight bytes each |
| `0x0F4` | 40 | 10 delayed-event free flags; any nonzero value means free |
| `0x11C` | 160 | 10 `{frame, event, argument1, argument2}` records, 16 bytes each |
| `0x1BC` | — | End of object |

The original executable confirms the allocation size: `li r3, 0x1bc` at
`0x8002946c`, allocator call at `0x80029470`, then event-manager constructor
call at `0x80029474`. The harness checks those bytes directly.

The upstream `include/DUN_Events.h` had untyped trailing fields extending to
`0x1c8`. It now defines ten typed delayed-event records and asserts the correct
`0x1bc` size. `ClearDelayedQueue` uses the named free-flag array; its offset
remains `0xf4`. The PowerPC research compilation also validates the production
header's record sizes. The production assembly bodies remain in place until
the legacy toolchain can verify instruction matching.

## Behavior that must be preserved

The event category is `event >> 8`. A handler matches when
`(mask & category) == category`, so category zero matches every occupied
handler, including one with a zero mask. This is a containment check rather
than an equality check or a test for any shared bit.

Resets clear occupancy/free flags and the appropriate counter only. They do not
zero old callbacks, masks, due frames, or event arguments. Inactive payloads
are ignored until a slot is used again.

The clock logic subtracts 32,000 at most once. Delayed dispatch uses the unsigned
comparison `currentFrame >= dueFrame`; it does not use wrap-aware ordering.
For example, scheduling delay 20 at frame 31,990 stores due frame 10, and the
event fires on the next tick at frame 31,991. Scheduling delay zero at frame
31,999 stores due frame 31,999; after the clock wraps to zero the event remains
pending. These outcomes are confirmed against the original instructions.

Callbacks execute immediately, and later handlers and delayed slots are read
after the callback returns. A callback can disable or attach a later handler,
change the clock, post another event recursively, reset the manager, or queue
more work. A newly queued event in a later slot may run in the same tick.
An event inserted into an already visited slot waits until the next tick.
The currently dispatching queue slot remains occupied until dispatch returns,
which matters when a callback tries to insert into a full queue.

## Verification

The completed suite passed **24,757 top-level calls in 589 scenarios**, comparing
**3,096 callback invocations** as well as persistent object state and surrounding
memory after every call, on both reconstructed PowerPC code and the native
Windows core. Candidate state is not restored from the original between calls:
all three machines independently execute each full sequence.

| Routine | Calls |
| --- | ---: |
| Constructor | 589 |
| Reset clock and queues | 2,147 |
| Reset all | 2,137 |
| Reset handlers | 2,189 |
| Clear delayed queue | 2,189 |
| Attach handler | 2,224 |
| Post event | 2,226 |
| Add delayed event | 2,240 |
| Schedule frame-delayed event | 2,220 |
| Advance frame | 6,596 |

The 89 targeted scenarios cover slot capacity, non-boolean occupancy values,
mask semantics, frame boundaries, large delays and integer overflow, callback
order, and callback mutation. Another 500 seeded random sequences each execute
48 operations on persistent state.

Callbacks are actual compiled PowerPC code from
`research/event_callback_fixture.cpp`, executed identically in both machines.
For recursive operations the fixture calls the original implementation in the
reference machine and the reconstructed implementation in the candidate
machine. Callback entry hooks record arguments and order; they do not replace
the callback's behavior with a Python model.

The same fixture source compiles into native Windows callbacks, where nested
operations call the actual native recovered routines. The adapter normalizes
only serialized function pointers and byte order before comparing complete
state. See [PC_PORT.md](PC_PORT.md).

The report is `build/research/event-verification.json`; original instructions
are generated as `build/research/events-original.dump`. The shared compiler
and CPU harness is `tools/ppc_harness.py`.

Limits: finite behavioral coverage under Unicorn, no instruction matching, and
no full-game rebuild or gameplay validation. Callback fixtures exercise test
behaviors rather than the game's entire collection of event handlers.
