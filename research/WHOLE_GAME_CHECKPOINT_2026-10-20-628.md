# Checkpoint 628: embedded audio/CARD/EXI callback drafts

Expanded the explicitly **UNVERIFIED** source draft for the `0x8009D2A0`
1,280-byte span. Alongside the stream dispatcher, it now represents the four
local callback blocks at `0x8009D484`, `0x8009D55C`, `0x8009D674`, and
`0x8009D71C` covering CARD abort/retry and EXI completion/probe handling.

The code remains unbuilt and unverified. The inventory remains at 237 assembly
fallbacks. Next address-ordered fallback: `__CARDReadStatus` at `0x8009D860`.
