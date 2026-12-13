# func_8009F708 draft — UNVERIFIED

An explicitly **UNVERIFIED** source-level draft for `func_8009F708` at
`0x8009F708` (0x58C bytes) is in `research/whole_routine_candidates.cpp`.
The assembly indicates this is a CARD directory/FAT consistency operation:
it obtains and validates the slot control block, validates redundant pages,
selects or initializes page copies, walks directory allocation chains,
reconciles free-block information, refreshes checksums when the map changes,
and dispatches the appropriate async or callback completion path.

The draft converts the visible loops and page operations into C++, but the
on-card field interpretation and several branch interactions are still
provisional. It has not been built or compared to the original. Do not count it
as a recovered function; the assembly fallback remains.
