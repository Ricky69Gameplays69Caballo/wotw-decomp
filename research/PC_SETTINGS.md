# Persistent PC preferences

Interactive Quick Game and mode-menu launches restore language, confirmed
music/effects volumes and the five Fight Settings values. Language changes save
immediately. Audio/Fight Settings previews stay temporary until Confirm; B/Back
cancels without replacing saved choices. Saving a value does not imply its full
gameplay consumer is ported: effects, rumble and match rules remain
partly or wholly unfinished.

The file is `game/assets/pc_settings.bin`, beside the extracted `files` directory.
Direct arena launchers also read its music volume and player-marker visibility.
The Player markers setting now controls the original overhead numbered arrows
in Quick Game and direct arenas; see [PLAYER_MARKERS.md](PLAYER_MARKERS.md).
It is ignored local PC data,
not a GameCube memory card, unlock or campaign save. Developer U access is not
persisted. Original RVZ/DOL/resources are untouched.

Missing files retain defaults without writing on launch. Invalid/unreadable
files retain defaults and emit a diagnostic; a later real setting change can
replace invalid data with valid preferences. Failed writes retain the current
session. Saves write and flush a private temporary, then replace the destination
with `MoveFileEx(REPLACE_EXISTING | WRITE_THROUGH)`. Failed replacement cleans up
that temporary. Loaders validate the whole file before applying fields.
Rendering/export tests bypass installed preferences.

## WPS1 version 1

The file is 64 bytes, big-endian; gain fields preserve IEEE754 float bits.

| Offset | Field |
| --- | --- |
| 0 | `WPS1` |
| 4, 8 | Version 1, size 64 |
| 12 | Language 0..5 |
| 16, 20 | Finite music/effects gains 0..1 |
| 24 | Time 60/90/120 or `0xFFFFFFFF` |
| 28 | Rounds/lives setting 1/3/5 |
| 32 | Difficulty 0..2 |
| 36, 40 | Rumble/markers 0/1 |
| 44..59 | Reserved zero |
| 60 | CRC32 of preceding bytes |

The recovered menu methods still own confirm/cancel and value semantics. The
PC wrapper saves committed values when they change.

## Verification

`tools/verify_pc_settings.py --native-exe build/pc/wotw_core.exe` checks 24
independently encoded valid files; malformed length/version/checksum/ranges,
NaN, reserved bytes and arguments; missing files and failed directory replacement
with an untouched sentinel. Eight real frontend checks cover startup, previews,
Cancel/Confirm, language and a fresh frontend reload. A separate process reads
the final file. Disposable paths are used; installed preferences must remain
unchanged and no temporary files may leak. Reports bind source and executable.
Progression, unlock and original memory-card support remain unfinished.
