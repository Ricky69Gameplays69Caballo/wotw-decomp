# Checkpoint 625: debug exception reporter draft

Added an explicitly **UNVERIFIED** candidate for `__DBExceptionDestinationAux`
at `0x80092838` (72-byte inventory span). It transcribes the fatal debug path:
read the low-memory context token, call `OSReport`, call `OSDumpContext` with
the transformed pointer, and halt. Details:
`research/DB_EXCEPTION_DESTINATION_AUX_FIRST_DRAFT.md`.

No build, verifier, or execution was performed. The candidate is not credited;
the assembly fallback count remains 237. Next address-ordered fallback:
`DBPrintf` at `0x800928AC`.
