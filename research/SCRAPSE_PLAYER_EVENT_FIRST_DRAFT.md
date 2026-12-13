# Scrap player/event interaction — UNVERIFIED first draft

- Assembly body: `func_80072D68` at `0x80072D68`, 1,020 bytes through `0x80073170`
- Source: `asm/SpecialEvents/SE_Scrap.s`
- Draft: `research/unverified_candidates.cpp`, `ScrapSE_ProcessPlayerEvent_FirstDraft`
- Status: **UNVERIFIED**. No build, compiler, DOL comparison, or verifier was run.

The draft captures the stop/event-state gates, actor-slot guard, offset-adjusted contact point, arena bounds checks, event activation bookkeeping, level sound dispatch, camera shake, player shock, freeze/recovery-state dispatch, and the in-between `KnockedOverByForce` call.

The exact force-vector interpretation and several constants/player-object address calculations remain provisional. This draft is not counted as verified or as a completed inventory fallback.
