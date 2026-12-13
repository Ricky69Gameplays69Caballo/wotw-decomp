# PSMTXInverse first-draft reconstruction

Target: SDK routine `PSMTXInverse` at `0x80092928` (200 bytes), from the
GameCube GTJE5L revision 0 DOL.

## Recovered from the assembly

- ABI is consistent with `int PSMTXInverse(const Mtx src, Mtx inverse)`: source
  arrives in `r3`, destination in `r4`, and the function returns `0` or `1`.
- It reads only the upper-left 3x3 values of the 3x4 matrix. Source offsets
  are `0,4,8`, `16,20,24`, and `32,36,40`.
- It builds the nine cofactors and computes the determinant from the first
  column and cofactors (`m00*C00 + m10*C10 + m20*C20`).
- If the determinant compares equal to zero, it returns 0 before any output
  stores. Otherwise it writes the inverse 3x3 in 3x4 row layout, writes zero
  to offsets 12, 28, and 44, and returns 1.
- The reciprocal is not a normal division: the assembly uses `fres` and a
  Newton-style refinement. Cofactors/determinant use paired-single multiply,
  multiply-subtract and multiply-add operations.

## Candidate status and limitations

`research/unverified_candidates.cpp` contains a scalar C translation. It
captures the cofactor layout and the singular-matrix no-write behavior, but
ordinary float expressions and `/` do not reproduce the original fused
rounding or `fres` approximation. NaN, signed-zero, denormal and aliasing cases
also remain unexamined. The candidate is deliberately registered only as
`RECONSTRUCTED_UNVERIFIED`.

No compiler, build, verifier, emulator, or runtime was run for this draft.
Next work, if exact matching is desired, is to model paired-single lane and
rounding behavior plus `fres`, then run the routine-specific differential
verifier. Until then, this is a structural/math draft only.
