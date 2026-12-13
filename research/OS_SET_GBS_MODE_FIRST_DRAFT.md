# `OSSetGbsMode` — UNVERIFIED first draft

This explicitly **UNVERIFIED** draft covers the `OSSetGbsMode` symbol at
`0x8008CD50`, implemented as `OSSetGbsMode_UnverifiedDraft` in
`research/unverified_candidates.cpp`.

The assembly masks the requested value, forces reserved encodings to zero,
acquires the SRAM cache lock, compares the value with the halfword at cached
SRAM offset `+0x3C`, and conditionally writes it. The final `UnlockSram` call
uses `(1, 0x14)` after a change and `(0, 0x14)` otherwise. The draft exposes
interrupt and SRAM services as callbacks and adds a buffer-size guard.

The cached-image access on lock contention and the surrounding SRAM commit
semantics have not been established; the draft uses the provided image pointer
in both lock paths. The saved inventory labels the fallback as 216 bytes, while
the visible symbol body through its `blr` is shorter, so size attribution also
needs later reconciliation. No compiler, build, test, verifier, emulator,
original-code execution, or inventory regeneration was run. The saved
inventory snapshot still reports **237 assembly fallbacks**; this draft is not
counted as recovered.
