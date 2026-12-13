# Skyscraper piece renderer first draft — UNVERIFIED

`Skyscraper_RenderPiece_Draft` in `research/unverified_candidates.cpp` is a readable first pass at `func_80076A08` from `asm/SpecialEvents/SE_Skyscraper.s`.

- Assembly function span: `0x80076A08` through `0x80076DC8` (960 bytes).
- The inventory's 2,496-byte span is larger because adjacent code shares the grouped region; this draft only targets the function above.
- Recovered control flow: two per-piece gates; frame-dependent transform construction; authored translation interpolation; angle-table rotation and scale; alternate state alpha fade using the frame-rate global; render-list submission.
- Still uncertain: semantic names and exact roles of the rodata constants, several per-piece fields, matrix template/scale interpretation, and precise float operation ordering. The candidate is a rough translation of the visible assembly paths, not an ABI- or instruction-matching implementation.
- Status: **UNVERIFIED**. No build, emulator run, or differential verifier was run. Do not count this draft as recovered/verified coverage.

