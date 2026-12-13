# `__OSThreadInit` — UNVERIFIED first draft

This explicitly **UNVERIFIED** draft covers `__OSThreadInit` at `0x8008CE90`
(344 bytes), implemented as `OSInitThread_UnverifiedDraft` in
`research/unverified_candidates.cpp`.

The draft models initialization of the initial thread's OS fields and context,
the current-thread low-memory globals, 32 eight-byte queue headers, the
initial ready-queue head, scheduler globals, and the callback/stack-clear
operations. All original fixed-address memory is represented by explicit host
buffers or callbacks; the PowerPC sentinel write is mapped to a host-provided
four-byte region.

Several SDK helper effects and structure meanings are inferred from offsets
and call sites. In particular, the callback's registration semantics, initial
queue state, and the relationship between the host buffers and original OS
memory are not established. The draft is not claimed to reproduce OS thread
startup. No compiler, build, test, verifier, emulator, original-code execution,
or inventory regeneration was run. The saved inventory snapshot still reports
**237 assembly fallbacks**; this draft is not counted as recovered.
