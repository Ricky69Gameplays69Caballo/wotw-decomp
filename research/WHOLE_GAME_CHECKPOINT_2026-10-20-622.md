# Checkpoint 622: SI completion callback draft

Extended the explicitly **UNVERIFIED** candidate for the callback at
`0x80092000` using a static transcription of `asm/text_0x80079644.s`. The
candidate now includes its completion status/time update, active-query mask
gate, wireless-ID classification, masked `0x4E10` probe, status-driven ID
replacement paths, and four callback-slot dispatch.

Corrected the first wireless-ID branch to issue the masked `0x4E10` request
directly when the returned ID is nonzero and has bit 20 set. Other branches
compare the returned and status IDs, conditionally set the wireless ID, and
issue the standard `0x4E` request or dispatch callbacks.

No build, verifier, or runtime comparison was performed. This does not change
the verified routine inventory; the count remains 237 assembly fallbacks.
Continue with a static control-flow audit of `SITransfer` at `0x80091E94` and
its local alarm callback at `0x80091E08`.
