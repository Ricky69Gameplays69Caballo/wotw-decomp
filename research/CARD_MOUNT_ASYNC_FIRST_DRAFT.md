# CARDMountAsync — UNVERIFIED first draft

This is an explicitly **UNVERIFIED** reconstruction draft for
`func_800A0450` at `0x800A0450` (416 bytes). The assembly indicates a
GameCube CARD mount path. The draft transcribes its channel/error gates,
critical-section ordering, `__CARDBlock` field writes, alarm cancellation,
callback registration, and final mount helper call.

The code is `CARDMountAsync_FirstDraft` in
`research/unverified_candidates.cpp`. Its host callbacks stand in for
`OSDisableInterrupts`, `OSRestoreInterrupts`, `func_800904E4`,
`func_8008F98C`, `func_8008F668`, `OSCancelAlarm`, `func_80090314`, and
`func_8009FF08`. The mount callback address is recorded as `0x800A0318`, the
default attach callback as `0x8009D480`, and the queued callback as
`0x8009D71C`; these remain address-level identifications from the assembly.

Open interpretation points include the exact semantics of the helper return
values, callback roles, the work-area preparation helper, and asynchronous
registration behavior. The PPC `rlwinm.` at `0x800A04E4` selects bit `0x8`;
the draft follows that bit mask. The `__CARDBlock` layout is modeled as two
`0x110`-byte records based on the instruction arithmetic and neighboring CARD
routines.

No compiler, build, test, verifier, emulator, original-code execution, or
inventory regeneration was run. The draft has not been credited as a recovered
routine; the saved inventory snapshot still reports **237 assembly fallbacks**.
