# Checkpoint 627: audio stream dispatcher draft

Added an explicitly **UNVERIFIED, partial** candidate for the dispatcher at
`0x8009D2A0`. It translates the state 0/1/2/4 branches, stream control, DVD
async operations, and callbacks. The 1,280-byte inventory span also includes
local helper code at `0x8009D484`, `0x8009D55C`, and `0x8009D674`, which remains
unreconstructed. Details: `research/FUNC_8009D2A0_FIRST_DRAFT.md`.

No build, verifier, or execution was performed. The inventory remains at 237
assembly fallbacks, with no credit for the partial draft.
