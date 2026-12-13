# Wild West tornado endpoint motion — unverified first draft

This is an explicitly **UNVERIFIED** partial translation of three
`TornadoUpdate__7CPlayerP5Vec3Ff` branches inside `func_80077ED4`:

- `0x800785DC–0x80078644`: for tornado timer values through `0x3B`, advance
  the per-player angle at event offset `+0x58 + player*0x0C`, wrap it using
  constants at `0x800F693C` and `0x800F6940`, and target the event vector at
  `+0xC08`.
- `0x80078714–0x80078768`: for timer values `0x168–0x1F3`, target the static
  vector at `0x800F6898` and pass the scalar at `0x800F6954`.
- `0x80078648–0x80078710`: for timer values `0x3C–0x167`, advance the angle,
  derive a six-degree-per-tick table index, and calculate an expanding orbit
  around the event origin using sine/cosine tables and scalar constants.

The draft is `WildWest_TornadoEndpointMotion_PartialDraft` in
`research/unverified_candidates.cpp`. Its host callback represents the
`TornadoUpdate` call. The caller must already have advanced the timer and
confirmed that the player's tornado marker is active.

It does not model nearest-player selection, the 500-frame release path, or the
full `func_80077ED4` routine. The float arithmetic and table interpretation
remain unverified. No build,
test, verifier, original-code execution, or inventory regeneration was run.
