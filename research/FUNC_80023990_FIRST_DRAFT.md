# `func_80023990` first draft

**Address:** `0x80023990`  
**Length:** 436 bytes  
**Status:** first-draft C translation; not verified or built.

This frontend handler resets its own base state, initializes the participant
manager with mode `1`, then walks the participant count stored at control
object offset `+8`. A nonzero result from `func_80015994` skips that
participant. Otherwise it checks raw action IDs in order: `1` selects/locks
the current child and returns `0x10`; `2` plays frontend sound `1`, returns
`4` if no child was selected, or clears the selection; `4` and `3` dispatch
the child helpers at `0x8001288C` and `0x80012988` only while the selection
flag at object `+0xA9C` is clear. The action-1 path also records the
participant index in manager bytes `+0x56E` and `+0x56F`, writes `1` to
`+0x577`, and copies the prior manager status to `+0x560`.

The implementation preserves these numeric actions and return values without
assigning unconfirmed menu labels. The participant index is byte-sized, as in
the original loop. The original routine returns `10` after exhausting all
participants. See `research/unverified_candidates.cpp` for the draft.

No verifier, compiler, build, emulator, or runtime was run.
