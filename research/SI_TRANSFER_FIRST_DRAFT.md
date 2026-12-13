# SITransfer first draft — UNVERIFIED and incomplete

Target inventory entry: `SITransfer`, `0x80091E94`, 1,028 bytes. Its assembly
is in `asm/text_0x80079644.s`. The nearby local alarm callback at
`0x80091E08` is included because the transfer entry schedules it.

The candidate currently models:

- per-channel queue arbitration against the record sentinel and global active
  channel;
- timeout/deadline calculation using `__OSGetSystemTime` at `0x8008E868` and
  per-channel time adjustment words;
- immediate submission through `func_80091850`;
- delayed submission with `OSSetAlarm` at `0x80089278`;
- storage of the queued request in the 32-byte SI channel record; and
- retry/free behavior in the local alarm callback; and
- a draft of the completion callback at `0x80092000`, including its status
  gates, active-mask update, wireless-ID branches, 0x4E follow-up requests,
  and callback-slot drain.

This remains an **UNVERIFIED reconstruction**. The callback decision tree has
been transcribed from the static assembly labels: the nonzero wireless ID with
bit 20 set sends a masked `0x4E10` query; otherwise status bit 20 selects the
compare/update branch, with status bit 30 selecting the fallback ID
initialization. The SITransfer entry and local alarm retry callback have also
been reread against their assembly control flow. The code has not been
compiled, run, or compared with the original. Do not credit the routine or
reduce the assembly fallback count.
