# `func_80077ED4` — UNVERIFIED partial draft

- Address: `0x80077ED4`
- Inventory span: 4,284 bytes
- Assembly source: `asm/SpecialEvents/SE_WildWest.s`
- Draft source: `research/unverified_candidates.cpp`, `WildWest_EventUpdate_PartialDraft`
- Drafted assembly window: entry through `0x80078500`, about 1,580 bytes, plus a separate partial helper for active-tornado timer/release bookkeeping from `0x80078560` through `0x800789D8`
- Status: **UNVERIFIED**. No compilation, build, DOL comparison, or routine verification was run.

The main partial covers the event's global-active gate, asset/frame-counter prefix, state-2 orbit phase and fragment angle updates, actor vector-enumerator calls, and the state-dependent sway angle. The additional helper records the active-tornado timer progression and end-of-cycle marker clear. It does not implement the orbit interpolation, player acquisition/impact handling, or the remaining state-machine tail.

The resource counter interpretation, actor-vector helper ABI, table bases, and some rodata-derived values are provisional. The helper omits the original release call's vector argument. The source is a research draft only and receives no inventory or verified-coverage credit.
