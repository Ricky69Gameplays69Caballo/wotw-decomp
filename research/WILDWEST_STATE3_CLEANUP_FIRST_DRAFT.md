# Wild West state-3 terminal cleanup — UNVERIFIED partial draft

This is a partial translation of `func_80077ED4` at DOL addresses
`0x80078EB4–0x80078F68`. It is explicitly unverified: no build, runtime, or
DOL comparison was run.

The draft was added to
`research/unverified_candidates.cpp` as
`WildWest_State3TerminalCleanup_PartialDraft`. It models the state-3 tick
counter and the terminal 60-tick branch. The branch resets the timer and event
state, chooses the next random wait in the original `[0x960, 0xBB8]` request
range, removes both camera control points, resets their identifiers to `0xC7`,
stops the three event audio handles at offsets `0xAC`, `0xB4`, and `0xBC`, and
clears the documented timer fields.

Engine calls are represented by explicit host callbacks. The random helper's
return convention, callback side effects, and whole-event call ordering are
not verified. The draft does not recover the remaining `func_80077ED4` body,
including tornado acquisition, force/release geometry, and other state paths.
