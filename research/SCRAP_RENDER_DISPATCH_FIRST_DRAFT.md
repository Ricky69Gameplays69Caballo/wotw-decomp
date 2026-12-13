# Scrap arena render dispatch and callbacks — first drafts

Assembly source: `asm/SpecialEvents/SE_Scrap.s`, addresses
`0x80073F58–0x80073FEC`.

## `func_80073F58` (`0x80073F58`, 132 bytes)

The dispatcher returns without rendering when object word `+0xBB4` is nonzero.
Otherwise it reads byte `+0xBC0` and dispatches to the Scrap renderer at
`0x80073A40`:

- states 1 and 3 call it with variant 1;
- state 2 calls with variant 0 when word `+0xBAC` is nonzero, and variant 1
  when it is zero;
- state 4 calls with variant 0;
- other states do not call the renderer.

The translation is in `research/unverified_candidates.cpp`. The names and
meanings of all three fields remain unknown.

## Null callback leaves

`func_80073FDC` and `func_80073FE4` each return integer zero; each is eight
bytes. The candidate bodies are direct constant-return drafts.

## Larger renderer still missing

`func_80073A40` is a 1,304-byte renderer and remains an assembly fallback. The
assembly shows it installing the event lighting environment, using three
geometry indices from object bytes `+0x69..+0x6B` with `0x9C`-byte geometry
records, and constructing CRotMatrix/PSR matrix transforms for several render
objects. It transforms event offsets into world positions, computes a
sin/cos-driven animated offset from a transformed point and raw constants
`0x800F6518–0x800F652C`, updates event position fields `+0x4C..+0x54`, then
clips/submits multiple objects. Argument `r4` controls an additional draw
branch around `0x80073E08`; it does not suppress all other submissions. The
repeated transforms and their data dependencies still need a full source
translation. The inventory now splits this renderer from its dispatcher and
two leaves; that span correction is not a verification result.

No verifier, compiler, source build, emulator, or runtime was run for these
drafts.
