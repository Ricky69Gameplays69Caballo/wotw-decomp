# func_800C6974 first draft — UNVERIFIED

Address `0x800C6974`, 652-byte stream scheduler. The candidate in `research/unverified_candidates.cpp` walks the eight stream rows, handles a stream state transition, kicks decode work, and schedules another disc read when the row has no outstanding operation.

Several row fields and the helper-call argument roles are provisional. No compile, emulator run, or comparison against the DOL was performed. This draft does not count as verified progress.
