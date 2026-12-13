# Checkpoint 626: DBPrintf draft

Added an explicitly **UNVERIFIED** high-level candidate for `DBPrintf` at
`0x800928AC` (80-byte fallback). The assembly only spills variadic register
arguments into its stack frame before returning; the draft is a no-op and
notes that frame-local spill effects are not modeled. Details:
`research/DBPRINTF_FIRST_DRAFT.md`.

The prior debug exception helper remains unverified. The inventory remains at
237 assembly fallbacks. No build or verifier was run. Next fallback:
`func_8009D2A0` at `0x8009D2A0`.
