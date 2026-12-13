# Wild West tornado release selection — unverified first draft

This is an explicitly **UNVERIFIED** translation of the 500+ tick branch of
`func_80077ED4`, corresponding to `0x8007876C–0x800789D8`, plus the observed
release/marker-clear tail at `0x80078984–0x800789D8`.

The draft reads five authored destinations at `0x800F68A4`, walks the current
player block's byte-sized actor count at `+0xB8B2` and pointer list at
`+0xB8B4`, and compares each listed actor position (`actor + 0xB300`) with each
destination. Eligible destinations are compared by squared distance from the
event origin (`self + 0xC08`). It defaults to the vector at `0x800F6898`,
passes the selected vector and `0x800F6954` to a host `release_player`
callback, and clears the per-player event marker at `self + 0x50 + index*0xC`.

The source is `WildWest_TornadoSelectReleasePosition_PartialDraft` in
`research/unverified_candidates.cpp`. This isolates the branch and does not
complete the parent routine. The interpretation of the actor list and exact
floating-point/NaN behavior are provisional. No build, test, verifier,
original-code execution, or inventory regeneration was run.

The adjacent `WildWest_TornadoAdvancePlayers_PartialDraft` connects the
previously separate timer, target-motion, and release drafts for a frame. It
increments each marked player's timer, forces the release threshold when the
event is in state 0 or 3, dispatches to the endpoint motion helper below the
threshold, and dispatches to this release selector above it. Its frame-level
integration is also **UNVERIFIED** and does not claim the whole event routine.
