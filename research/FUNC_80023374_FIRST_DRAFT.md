# `func_80023374` first draft

**Address:** `0x80023374`  
**Length:** 532 bytes  
**Status:** first-draft C translation; not verified or built.

This initializer builds child controls at object offsets `+0x20`, `+0xAC`, and
`+0x13C`, plus a paired sub-control at `+0x1CC`. Their resource IDs are
`0x5B`, `0x14`, and `0x6B`; child resources/state IDs include `0x24`, `0x16`,
and the sub-control pair `0x4C`/`0x4B`. It writes layout values to the parent,
enables the children, and sets parent state bytes/words including `+0x138`,
`+0x210`, and `+0x214`.

The callback table at `object+0x1C` supplies four child callbacks at
`+0x38/+0x3C`, two indexed callbacks at `+0x50/+0x54`, and a final callback at
`+0x30/+0x34`. The sequence and arguments are retained from the assembly.
Semantic names for the controls and constants remain unknown. The source is
in `research/unverified_candidates.cpp`; no verifier, compiler, or build was
run.
