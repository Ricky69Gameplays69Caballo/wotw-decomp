# `func_80023588` first draft

**Address:** `0x80023588`  
**Length:** 596 bytes  
**Status:** first-draft C translation; not verified or built.

The routine initializes the frontend control subsystem, then returns 8 if the
participant-manager status query is nonzero. Otherwise it visits four
participant indices. Action IDs 6 and 5 dispatch child callbacks from the
table at `object+0x1C` (`+0x40/+0x44`, `+0x48/+0x4C`). Action 2 plays sound 1
and returns 6. Actions 4, 3, and 1 play sound `0x13`; when the current child
pointer equals `object+0xAC`, they set, clear, or toggle the signed state byte
at `+0x138`. For action 1, if the current child equals `object+0x13C`, the
routine also writes whether that state equals 1 to global word `0x801A5BF4`.

After the loop it selects child resource `0x16` for state 0 or `0x15` for
state 1, then returns 9. Other state values skip the resource change and still
return 9. Action names remain unknown; this draft retains the raw action IDs.
Source is in `research/unverified_candidates.cpp`. No verifier, compiler, or
build was run.
