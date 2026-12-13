# BAD animation data reader draft — UNVERIFIED

`ReadBadAnimationData_Draft` in `research/unverified_candidates.cpp` is a first-pass reconstruction of `func_800AE274` (`0x800AE274`, inventory span 972 bytes; visible function returns at `0x800AE63C`).

The assembly identifies a callback-based 16-byte read, `GAD\x03` magic check, allocator call, variable block read, 0x20-byte record traversal, selected relative-pointer rebasing, and 0x120-byte runtime descriptor allocations for sentinel-marked entries. The exact header field meanings, callback success convention, pointer-pair semantics, descriptor layout, and some count relationships are still inferred. Error and allocation-failure cleanup behavior is not fully recovered.

Status: **UNVERIFIED**. This draft has not been built or executed and must not be counted as verified coverage.

