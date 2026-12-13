# `func_8006CF38` first draft

**Address:** `0x8006CF38`  
**Length:** 52 bytes  
**Status:** first-draft C translation; not verified or built.

The routine receives an event-owner pointer in `r3`. The assembly reads the
game-global pointer from `0x801A5B44`, loads a service pointer from global
offset `0x2D894`, computes `event_owner + 0xDC`, and calls
`func_8007B9F8(service, event_owner + 0xDC)`. It then returns without using
the callee's result.

The translation is in `research/unverified_candidates.cpp`. The service
pointer's semantic identity and the payload's concrete type are still
unknown; those names are intentionally descriptive placeholders. This draft
was reconstructed from `asm/SpecialEvents/SE_Haunted.s`; no verifier, compiler,
or build was run for it.
