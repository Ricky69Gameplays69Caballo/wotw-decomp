# Wild West tornado acquisition — unverified first draft

This is an explicitly **UNVERIFIED** partial translation of
`func_80077ED4` at `0x800789D8–0x80078B44`. For an unmarked player while the
event is in state 2, it reads player coordinates from the observed
`game + player*0xB400 + 0xB820` block and compares them with the event origin
at `+0xC08`.

The draft represents the three outcomes present in the assembly:

1. Outside the outer radius: no action.
2. Between the inner and outer thresholds: send a distance-squared-scaled
   external-force vector through a host callback.
3. Inside the inner threshold: mark the player as controlled, call the
   `TornadoHasControl` adapter, write the angle field, and initialize its
   tornado timer from vertical distance.

The implementation is `WildWest_TornadoAcquirePlayer_PartialDraft` in
`research/unverified_candidates.cpp`. PPC fused arithmetic, unordered float
comparisons, host callback effects, and the surrounding frame integration are
not verified. This fragment does not implement the separate 500+ tick
nearest-player selection/release path and does not complete the parent
routine. No build, test, verifier, original-code execution, or inventory
regeneration was run.
