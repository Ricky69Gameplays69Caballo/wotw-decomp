# `__OSInitSystemCall` — UNVERIFIED first draft

This explicitly **UNVERIFIED** draft covers `__OSInitSystemCall` at
`0x8008CE28` (104 bytes), implemented as `OSInitSystemCall_UnverifiedDraft`
in `research/unverified_candidates.cpp`.

The routine copies `0x1C` bytes from the local system-call handler at
`0x8008CE08` to the vector at `0x80000C00`, flushes a `0x100`-byte data-cache
range, executes `sync`, and invalidates a `0x100`-byte instruction-cache
range. The draft expresses these operations through host pointers and cache
callbacks rather than PowerPC absolute addresses.

It assumes the handler bytes are supplied correctly and does not reproduce the
handler body itself in C++. The host size checks are portability guards, not
original behavior. No compiler, build, test, verifier, emulator, original-code
execution, or inventory regeneration was run. The saved inventory snapshot
still reports **237 assembly fallbacks**; this draft is not counted as
recovered.
