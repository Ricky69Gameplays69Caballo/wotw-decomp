# Scrap special-event initializer — UNVERIFIED first draft

- Assembly entry: `LoadAndInitialiseData__8CScrapSE` at `0x80072A64`
- Source: `asm/SpecialEvents/SE_Scrap.s`
- Draft: `research/unverified_candidates.cpp`, `ScrapSE_LoadAndInitialiseData_FirstDraft`
- Drafted entry-body span: `0xA8` bytes, through the return at `0x80072B0C`
- Status: **UNVERIFIED**. No build, compiler, DOL comparison, or verifier was run.

The draft translates the method's GDS load, four geometry-handle lookups, sentinel initialization at object offset `0xBE0`, BAD load, and completion flag at `0xBC4`.

The inventory snapshot assigns a 4,060-byte contiguous span to this symbol, while this entry returns at `0x80072B0C` and another body begins at `0x80072B10`. This draft covers only the named entry body; it does not claim that the remaining contiguous Scrap event region has been decompiled. Its external-call prototypes and host-pointer representation are provisional.
