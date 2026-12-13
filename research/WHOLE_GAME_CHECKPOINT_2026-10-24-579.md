# Whole-game checkpoint 579 — binary64 rounding helper draft

Date: 2026-10-24  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0

## Work added

- Added `DoubleRoundToIntegral_UnverifiedDraft`, a semantic reconstruction of
  `func_80085E38` (`0x80085E38`, 372 bytes), in
  `research/unverified_candidates.cpp`.
- The draft covers exponent classification, integral large finite values,
  exponent-`0x7FF` doubling, and the fractional rounding path. The detailed
  PPC rounding-magic sequence is represented by `std::nearbyint`; exact tie,
  NaN payload, and host rounding-mode behavior are not recovered.
- Latest existing inventory snapshot remains 237 assembly fallbacks and
  1,631 / 2,488 verified routines. This semantic draft receives no verified
  inventory credit.

## Verification policy

No build, compiler, test, verifier, emulator, original-code execution, or
inventory regeneration was run. The code remains **UNVERIFIED**.

## Next work

Continue recovering remaining assembly routines as explicitly unverified
source; keep verified metrics separate from draft progress.
