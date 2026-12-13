# Scrap special-event round reset — UNVERIFIED first draft

- Assembly body: `0x80072B10` through return at `0x80072CAC` (`0x19C` bytes)
- Source: `asm/SpecialEvents/SE_Scrap.s`
- Draft: `research/unverified_candidates.cpp`, `ScrapSE_BeginRoundState_FirstDraft`
- Status: **UNVERIFIED**. No build, compiler, DOL comparison, or verifier was run.

The translation follows the round timer initialization, fps-scaled random delay, actor setup calls, camera-control-point cleanup, camera-origin copies, conditional resource-frame copy, per-actor array clears, and sound-event reset visible in this body.

External function addresses, ABI types, and some field interpretations remain provisional. The function was recovered from its contiguous assembly body; it is not credited in the existing inventory snapshot.
