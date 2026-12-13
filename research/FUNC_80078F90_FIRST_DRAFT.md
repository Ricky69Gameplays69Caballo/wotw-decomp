# `func_80078F90` — UNVERIFIED first draft

- Address: `0x80078F90`
- Inventory span: 1,624 bytes
- Assembly source: `asm/SpecialEvents/SE_WildWest.s`
- Draft source: `research/unverified_candidates.cpp`, `WildWest_RenderUpdate_Draft`
- Status: **UNVERIFIED**. This is a source draft from assembly reading only. It was not compiled, built, or compared with the DOL.

The draft follows the routine's major rendering branches: state-2 paired actor-associated objects, a five-record transform/render loop, the camera-relative target path with opacity handling, and the final event-lighting/model pass. It uses the visible object offsets and direct renderer/math call sites as scaffolding.

Still provisional: the identity and ownership of several render records, actor-table aliases, portions of the transform basis, opacity conversion, and the exact renderer-service ABI. Some writes in the draft are knowingly expressed through raw offsets and must be revisited before any verification or integration. It is not counted in verified coverage.
