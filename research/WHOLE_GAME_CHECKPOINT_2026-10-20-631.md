# Checkpoint 631: CARD async setup draft

Added an explicitly **UNVERIFIED** candidate for `func_8009DDDC` at
`0x8009DDDC` (436 bytes). It records ready/completion callbacks, installs the
EXI probe callback, begins the CARD operation, and reproduces the command-based
alarm setup from static assembly flow. Delay arithmetic and helper ABI remain
uncertain. No build or verifier was run. Inventory remains at 237.
