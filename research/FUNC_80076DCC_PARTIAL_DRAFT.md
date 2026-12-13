# Skyscraper event update partial draft — UNVERIFIED

`Skyscraper_UpdateEvent_Draft` in `research/unverified_candidates.cpp` is a broad first-pass translation of the routine beginning at `0x80076DCC` and returning at `0x800773C4` (1,528 bytes).

The draft covers the observed global-event counter gate, per-frame element update, state transitions 0/1/2/4, camera control-point creation/removal, spline and matrix work, shadow-query path, six-character alpha pass, geometry-frame cycling, and final sound dispatch. Several service signatures, shadow outputs, overlapping byte arrays, and floating-point expressions are approximated from register use. Treat it as incomplete until reviewed against assembly and marked explicitly UNVERIFIED.

Status: **UNVERIFIED, PARTIAL**. No build, test, emulator run, or verifier was run. It adds no verified function or byte coverage.

