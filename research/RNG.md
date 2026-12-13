# RNG reconstruction

Target: GameCube `GTJE5L` revision 0, DOL SHA-1
`a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`.

| Original symbol | Address | Recovered behavior |
| --- | --- | --- |
| `DUN_sgenrand__FUi` | `0x80004980` | Fill 624 words using `state[i] = 69069 * state[i-1]` modulo 2^32 |
| `func_800049D4` | `0x800049D4` | Older MT generator, with output masked to 15 bits |
| `DUN_frand__Fv` | `0x80004B70` | One draw divided by float `32767.0`, inclusive of 0 and 1 |
| `func_80004BBC` | `0x80004BBC` | One draw masked to 8 bits |
| `func_80004BE0` | `0x80004BE0` | Two draws: sign bit 0x80 of first, float magnitude from second |
| `DUN_RandomNumber__Fii` | `0x80004C18` | Inclusive offset modulo rounded absolute difference plus one, added to first argument |

The seed function leaves the index at 624. The index's disc initializer is 625,
which causes the first generator call to seed with 4357. The two-entry twist
table is `{0, 0x9908b0df}`.

## State and constants

| Address | Meaning |
| --- | --- |
| `0x80192480` | 624 unsigned 32-bit state words in BSS |
| `0x800FB5C0` | Signed current index |
| `0x800FB5C4` | Two-entry twist table |
| `0x800EEBF8` | Float divisor 32767.0 |
| `0x800EEC08` | Double 2147483648.0 used by float-to-unsigned conversion |

The name suggestions for the unnamed routines are `DUN_Rand15`, `DUN_RandByte`,
and `DUN_SignedFrand`; the original labels remain in the candidate source so
the recovered semantics are not mistaken for known original names.

## Preserved details

This is not the modern standard-library MT19937 seeding scheme. Seed zero
produces all-zero state. Replacing it with `std::mt19937` changes the sequence.
The generator's 15-bit mask, the byte wrapper's additional mask, and the signed
float wrapper's separate sign draw must all be preserved.

`DUN_RandomNumber(30, 20)` produces values from 30 through 40 for those small
bounds. It does not reorder them. For large differences, the original converts
through single precision before building the modulus; retaining that rounding
is required. The C++ candidate uses explicit unsigned arithmetic for wrapping
subtraction/addition and signed conversion steps corresponding to the original
PowerPC instructions. The zero-width branch returns zero without consuming a
draw, though normal tested signed-int inputs do not reach that branch.

## Verification evidence

The harness independently runs the original instructions from `baserom.dol`
and PowerPC instructions compiled from the actual C++ candidate file. It checks
return-register bits, all 624 state words, the index, and surrounding memory
after every call. The seed routine has no specified return value, so only its
state effects are compared.

The completed run passed **56,702 calls** on both reconstructed PowerPC code and
the native Windows core. The native executable checks identical return bits,
all 624 state words, and the index; surrounding-memory guards are checked by
the PowerPC harness.

| Routine | Compared calls |
| --- | ---: |
| Seed | 24 |
| 15-bit draw | 44,766 |
| Float draw | 2,510 |
| Byte draw | 2,449 |
| Signed float draw | 2,481 |
| Bounded draw | 4,472 |

Coverage includes initial automatic seeding, 23 explicit seeds, more than three
state refills per seed, positive/negative/reversed/equal ranges, signed-int
extremes, the single-precision integer boundary, arbitrary state patterns at
indices around both twist loops and refill boundaries, and 5,000 interleaved
calls. The machine-readable report is regenerated under `build/research/`.

The native build and its test protocol are described in [PC_PORT.md](PC_PORT.md).

Limitations: finite test coverage, Unicorn reference CPU semantics, no original compiler
instruction matching, and no full-game integration or gameplay validation.
The candidate remains separate from `obj_files.mk` and existing assembly.
