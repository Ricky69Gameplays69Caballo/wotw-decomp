# Whole-game decompilation checkpoint 604

- Added `OSCheckThreads_UnverifiedDraft` for `func_8008E04C`, the 1,872-byte
  assembly fallback, in `research/unverified_candidates.cpp`.
- Draft models the ready-queue bitmap audit, global thread-list traversal,
  linkage and stack-guard checks, plus state-dependent scheduler invariants.
- Diagnostic/panic and helper predicates use explicit callbacks; those
  boundaries and the source draft remain **UNVERIFIED**. No inventory credit.
- Saved inventory snapshot still reports 237 assembly fallbacks / 252,572
  bytes. It was not regenerated.
- No build, test, verifier, emulator, or original-code execution was run, per
  the task instruction.
- Details: `research/THREAD_INVARIANT_CHECKER_FIRST_DRAFT.md`.
