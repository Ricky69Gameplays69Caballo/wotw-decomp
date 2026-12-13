# Binary64 round-to-integral helper — UNVERIFIED first draft

This semantic draft covers `func_80085E38` at `0x80085E38` (372 bytes). The
assembly extracts the binary64 exponent, preserves already-integral large
finite values, doubles values with exponent field `0x7FF`, and handles
fractional values through a rounding-magic and mantissa-mask sequence.

`DoubleRoundToIntegral_UnverifiedDraft` in
`research/unverified_candidates.cpp` expresses those broad cases and uses
`std::nearbyint` for the fractional range. It does not reproduce every
PowerPC bit operation, signaling-NaN payload behavior, or tie case, and is
explicitly **UNVERIFIED**.

No compiler, build, test, verifier, emulator, original-code execution, or
inventory regeneration was run. The latest existing inventory snapshot still
reports 237 assembly fallbacks; this draft has not been credited in it.
