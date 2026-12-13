# Original kitchen collision data: initial audit

Audited 2026-10-14. `tools/trace_kitchen_collision.py` executes the complete
original collision-prefix parser at `0x8000FC94` against the local kitchen TEC
file. It confirms every converted collision record and the returned prefix
boundary. This research prepares the full physics port; the native keyboard
preview still uses the conservative rendered-floor guard in [PLAYER_MOTION.md](PLAYER_MOTION.md).

`APP_LoadAndParseTechnicalData` at `0x8000FFA0` selects a 25-byte arena path from
`0x8010CFF0`, loads it, then calls `APP_ParseTechnicalData` at `0x8000FE70`.
That routine begins by calling `0x8000FC94`, then parses the remaining technical
data. The audit calls the prefix parser directly with a bounded scratch game
global and a separate copy of the original bytes. The original on-disk asset is
never modified.

## Confirmed prefix layout

The kitchen TEC file is 24,200 bytes. Its scalar words are little endian on disk;
the original parser converts them for GameCube and retains pointers into the
converted buffer.

| Offset / record | Contents |
| --- | --- |
| 0 | Four-byte static triangle count: 116 |
| 4 | 116 records of 68 bytes |
| 7,892 | Four-byte grouped-list count: 6 |
| Each group | Two three-float vectors, a four-byte triangle count, then 68-byte records |
| Group triangle counts | 12, 12, 12, 12, 12, 24 |
| 13,776 | End of the collision prefix returned by the original parser |
| Remaining 10,424 bytes | Additional technical data, outside this audit |

Each triangle contains sixteen float words and four trailing bytes. The first
four floats are a plane equation; the next nine are three XYZ vertices. The
following three floats repeat the normal in this asset. The audit preserves the
four trailing bytes without assigning unverified gameplay meanings to them.
The original conversion routine `0x800099D8` swaps all sixteen words and leaves
those final bytes intact.

The original game-global collision list at offset `0x2CC` receives the static
count and pointer. Offset `0x2D4` receives the group count. Group vectors go to
`0x2D8 + index*12` and `0x38C + index*12`; count/pointer pairs go to
`0x440 + index*8`. All 200 converted triangle records, vectors, counts and
pointers are checked against the original execution.

Static records 22 and 23 have plane `(0,1,0,0)`: the original ground at Y=0.
Together they cover the square X/Z=0..160, extending beneath the kitchen
fixtures. The rendered-floor mesh has a smaller visible outline with fixture
cutouts. The TEC also contains elevated horizontal surfaces and fixture faces.
Using the two ground triangles alone would therefore permit movement through
the cabinets; the complete collision response and player collision volumes are
needed before replacing the current preview guard.

## Remaining work

The original sphere/plane response at `0x80005704`, environment landscape paths
at `0x8002C414` and player collision resolution are still assembly-backed in the
repository. They need portable C/C++ implementations and differential checks,
including triangle edges, slopes, displacement, per-face flags and moving
group transforms. Player spheres, grounding, acceleration, gravity, jumping,
countertop access and prop/hazard collision must then be connected to the
character state machine.

Run the audit with the configured research Python:

```powershell
python tools/trace_kitchen_collision.py
```

Evidence is saved to `build/research/kitchen-collision-prefix.json`, including
the original DOL and TEC hashes, parser addresses, verified counts and scope.
This report verifies parsing only; it is separate from the native locomotion
and full regression reports.
