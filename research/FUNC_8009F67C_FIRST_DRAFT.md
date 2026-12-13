# func_8009F67C draft — UNVERIFIED

The source-level candidate for `func_8009F67C` at `0x8009F67C` is now
explicitly marked **UNVERIFIED** in `research/whole_routine_candidates.cpp`.
It propagates a negative validation result from `func_8009EF34`; otherwise it
adds the invalid-page counts returned by `func_8009F1B8` and
`func_8009F3F8`, returning 0 only when that sum is zero and -6 otherwise.

This control flow is transcribed from the assembly. It has not been built or
compared against the original at runtime, and remains an assembly fallback.
