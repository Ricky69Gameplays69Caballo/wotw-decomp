# Wild West state-2 active update — UNVERIFIED partial draft

Static C++ draft for `func_80077ED4`, DOL `0x80078D8C–0x80078EB0`.
No build, runtime, or original-DOL comparison was run.

Source: `research/unverified_candidates.cpp`,
`WildWest_State2ActiveUpdate_PartialDraft`.

The fragment dispatches the event-progress helper and moves the event to state
3 when that helper returns zero. It implements the signed 16-bit shake timer
gate at +0xA2, camera shake request when it expires, and the periodic level
sound-12 timer at +0xA8, using the observed constants and fixed-frame-rate
multipliers.

Calls to the event-progress helper, random generator, camera, and audio are
host callbacks. Their internals and interactions with the surrounding event
loop are outside this draft; the enclosing 4,284-byte routine remains
assembly-backed.
