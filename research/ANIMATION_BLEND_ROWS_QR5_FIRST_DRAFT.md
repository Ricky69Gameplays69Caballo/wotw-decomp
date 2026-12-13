# Animation row blending — UNVERIFIED first draft

This first draft translates `func_800BB9E4` at `0x800BB9E4` (308 bytes), a
frontend animation-row blending routine. It walks signed row indices at
`blend_record + 0x2E` until the `-1` terminator. For each in-range row it reads
the row's sample count, source packed vectors, and output indices, then
interpolates source vectors against the base pose with the row weight stored
at `blend_record + 0x44 + row_index*4`.

The original instructions use Gekko `psq_l` and `psq_st` with quantization
register 5. `AnimationBlendRows_QR5_FirstDraft` delegates packed vector loads
and stores to host callbacks; it expresses the recovered control flow and
blend operation but does not itself recover QR5 quantization or precisely
model PowerPC floating-point ordering. The implementation is in
`research/unverified_candidates.cpp` and is explicitly **UNVERIFIED**.

No compiler, build, test, verifier, emulator, original-code execution, or
inventory regeneration was run. The existing snapshot still counts this
routine as an assembly fallback because no credit has been applied to the
inventory.
