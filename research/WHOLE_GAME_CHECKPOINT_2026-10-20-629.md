# Checkpoint 629: CARD read-status draft

Added an explicitly **UNVERIFIED** source candidate for `__CARDReadStatus` at
`0x8009D860` (240 bytes). The draft follows EXI selection, the `0x83000000`
status command transfer, one-byte response read, transfer completion, deselect,
and combined error return. Its helper transfer routines remain assembly
fallbacks. No build or verifier was run. Inventory remains at 237.
