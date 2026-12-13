# `func_800A1E50` — UNVERIFIED first draft

This explicitly **UNVERIFIED** draft covers `func_800A1E50` at
`0x800A1E50` (440 bytes), in `research/unverified_candidates.cpp` as
`CARDWriteAsync_UnverifiedDraft`. The behavior resembles the CARD asynchronous
file-write path, but the source-level API name remains an inference; the
address-based routine name should be retained until call-site evidence settles
it.

The draft follows the assembly's main path: call `func_800A1804` with the file
handle, requested byte count and offset; require both values to align to the
channel block's sector size; find the file directory row from the handle's
file index; run `func_800A1018`; flush the caller buffer; store the callback
and buffer in the CARD block; then issue `func_8009E1E0` at
`sector_size * halfword(file_info + 0x10)`. Negative intermediate results
release the control block with that result; successful submission leaves the
asynchronous completion path in control.

The helper contracts and the precise file-info field names are still
unverified. The assembly also places `0x800A1DA0` in a caller-saved register
before the `func_8009E1E0` call; the callee body does not consume that register,
so the draft does not assign it a source-level meaning.

No compiler, build, test, verifier, emulator, original-code execution, or
inventory regeneration was run. The saved inventory snapshot still reports
**237 assembly fallbacks**; this draft is not counted as recovered.
