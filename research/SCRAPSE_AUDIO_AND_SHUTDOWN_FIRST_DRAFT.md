# Scrap audio helpers and shutdown — UNVERIFIED drafts

- Audio-event helper: `0x80072CB0`–`0x80072CE0` (48 bytes), candidate `ScrapSE_RefreshAudioEvent_FirstDraft`
- Shutdown helper: `0x80072CE4`–`0x80072D64` (128 bytes), candidate `ScrapSE_StopEvent_FirstDraft`
- Assembly: `asm/SpecialEvents/SE_Scrap.s`
- Candidate source: `research/unverified_candidates.cpp`
- Status: **UNVERIFIED**. No build, compiler, DOL comparison, or verifier was run.

The first body forwards the audio object and the event handle at `self+0xBCC` to the recovered audio helper. The second marks the event stopped, removes its camera control point when present, and stops the bound event when `self+0xBC8` is set. Helper ABI and host-pointer representation remain provisional.
