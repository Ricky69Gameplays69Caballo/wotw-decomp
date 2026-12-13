# Lab event initializer drafts — UNVERIFIED

The inventory currently groups a 1,564-byte region at `0x8006FA90`, but the assembly contains multiple adjacent return-terminated routines. This draft covers the 132-byte `LoadAndInitialiseData__6CLabSE` asset-loading routine and the following 220-byte setup routine at `0x8006FB14`.

The source resolves the three geometry lookups, loads the BAD resource, initializes event flags and randomized timers, and copies per-item pointers into event arrays. It is explicitly unverified and has not been built or compared with the original.

The same note now also includes first drafts for the adjacent 460-byte timed-trigger helper (`0x8006FBF4`) and 740-byte Lab event update (`0x8006FDC4`). These expand coverage across the grouped Lab code region, but all four routines remain UNVERIFIED.
