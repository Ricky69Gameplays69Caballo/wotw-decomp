# `func_80098D84` first-draft reconstruction

Target: `0x80098D84`, 424 bytes, in the audio-driver glue area of the GameCube
GTJE5L revision 0 DOL.

## Behavior read from assembly

The function takes two byte pointers, a signed-byte radius in `r5`, and a
signed-byte dead-zone amount in `r6`. It sign-extends the two input bytes,
zeros each component strictly inside `(-deadZone, deadZone)`, and otherwise
subtracts the dead-zone magnitude toward zero. It computes the squared radius
and squared adjusted vector length; if the vector lies outside the radius, it
scales both components by `radius / integerLength`, then stores the results as
bytes. Its caller `func_80098F2C` applies it to two pairs in each of four
12-byte records.

## Draft and limitations

The scalar C draft is in `research/unverified_candidates.cpp` and is listed in
`research/unverified_candidates.ld`. The original uses an FPR reciprocal-square-
root approximation, a refinement sequence, single-precision rounding, and
`fctiwz` to obtain the integer divisor. The draft uses `sqrtf` and C integer
conversion. Boundary values can therefore differ, and exact handling of
exceptional floating-point states is not represented. No verifier, compiler,
candidate build, emulator, or runtime was run.
