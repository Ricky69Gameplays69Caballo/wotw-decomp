"""Compare Fight Settings entry/process/rendering against the original PowerPC."""
import argparse
import copy
import hashlib
import json
import random
import shutil
import struct
import subprocess
import tempfile
from pathlib import Path
from native_pc import validate_native_build
from ppc_harness import PowerPCMachine, ROOT, begin_report
from trace_fight_settings import FightTrace, FIGHT, OFFSETS, SETTINGS, navigation_words, fight_bytes
from trace_frontend import label_bytes
from trace_fonts import GLOBAL, LABELS
from verify_textures import run, read_png
from verify_frontend import raster
from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import UC_PPC_REG_3, UC_PPC_REG_PC, UC_PPC_REG_LR

EMPTY = 0xffffffff
INPUT, FRONT = 0x81250000, 0x81280000
STATE_BYTES = 1904


def pack(state):
    return (struct.pack(">67I", *state["navigation"]) + state["frontend"] +
            struct.pack(">25I", *state["heights"], *state["suffixes"], *state["selectors"],
                        *state["settings"], state["language"], *state["pressed"]))


def unpack(data):
    words = struct.unpack_from(">25I", data, 1804)
    return {"navigation": list(struct.unpack_from(">67I", data)), "frontend": data[268:1804],
            **{name: list(words[n:n + 5]) for name, n in [("heights", 0), ("suffixes", 5), ("selectors", 10), ("settings", 15)]},
            "language": words[20], "pressed": list(words[21:])}


def pointer(index):
    return 0 if index == EMPTY else FIGHT + OFFSETS[index]


class LogicTrace:
    def __init__(self, initialized):
        self.machine = PowerPCMachine(initialized.dol, {"entry": (0x80022034, None), "process": (0x8002260c, "gpr")})
        self.cpu, self.initial, self.dol = self.machine.cpu, initialized.initial_fight, initialized.dol
        self.cpu.hook_add(UC_HOOK_CODE, self.hook)

    def reg(self, n):
        return self.cpu.reg_read(UC_PPC_REG_3 + n - 3)

    def finish(self, value=0):
        self.cpu.reg_write(UC_PPC_REG_3, value)
        self.cpu.reg_write(UC_PPC_REG_PC, self.cpu.reg_read(UC_PPC_REG_LR))

    def hook(self, cpu, pc, size, user):
        if pc == 0x8000650c:
            player, key = self.reg(5), self.reg(4)
            if self.reg(3) != INPUT or player >= 4 or key not in range(1, 7):
                raise AssertionError("Unexpected Fight Settings input query")
            self.effects.append([4, player, key]); self.finish(bool(self.state["pressed"][player] & (1 << key)))
        elif pc == 0x8007aaac:
            self.effects.append([5, self.reg(4), 0]); self.finish()

    def call(self, op, state):
        self.state, self.effects = state, []
        nav = state["navigation"]; data = bytearray(self.initial)
        struct.pack_into(">7I", data, 0, *[pointer(v) for v in nav[:6]], nav[6])
        for n, offset in enumerate(OFFSETS):
            flags = nav[7 + n * 6:13 + n * 6]
            for at, value in zip((0x44, 0x48, 0x50, 0x4c, 0x68, 0x6c), flags):
                struct.pack_into(">I", data, offset + at, pointer(value) if at >= 0x68 else value)
        for n, offset in enumerate(OFFSETS[1:6]):
            struct.pack_into(">I", data, offset + 0x74, state["heights"][n])
            data[offset + 0x8a] = state["suffixes"][n]; data[offset + 0x8c] = state["selectors"][n]
        self.cpu.mem_write(FIGHT - 16, b"\xa5" * 16 + bytes(data) + b"\x5a" * 16)
        self.cpu.mem_write(FRONT - 16, b"\xaa" * 16 + state["frontend"] + b"\x55" * 16)
        glob = bytearray(b"\x6b" * 0x2d900)
        for at, value in [(0x4fc, INPUT), (0x518, FRONT), (0x2d894, 0x81290000)]:
            struct.pack_into(">I", glob, at, value)
        self.cpu.mem_write(GLOBAL, bytes(glob))
        self.cpu.mem_write(0x801a5b44, struct.pack(">I", GLOBAL))
        static = bytearray(b"\x71" * 32)
        for n, (address, value) in enumerate(zip(SETTINGS, state["settings"])):
            at = address - 0x801a5bf8
            if n in (1, 2): static[at] = value
            else: struct.pack_into(">I", static, at, value)
        self.cpu.mem_write(0x801a5bf8, bytes(static))
        self.cpu.mem_write(0x8010d138, bytes([state["language"]]))
        destination = self.machine.call("process", FIGHT) if op else None
        if not op:
            self.machine.call("entry", FIGHT); destination = 7
            expected_height = self.dol.read(0x800f23ec if state["language"] == 3 else 0x800f23f0, 4)
            if bytes(self.cpu.mem_read(0x80173da8, 4)) != expected_height:
                raise AssertionError("Original global settings height differs")
        full = bytes(self.cpu.mem_read(FIGHT - 16, 0x5b8)); after = full[16:-16]
        front = bytes(self.cpu.mem_read(FRONT - 16, 0x620)); static_after = bytes(self.cpu.mem_read(0x801a5bf8, 32))
        if full[:16] != b"\xa5" * 16 or full[-16:] != b"\x5a" * 16 or front[:16] != b"\xaa" * 16 or front[-16:] != b"\x55" * 16:
            raise AssertionError("Fight Settings original exceeded object bounds")
        if bytes(self.cpu.mem_read(GLOBAL, len(glob))) != glob:
            raise AssertionError("Fight Settings changed unmodeled game-global fields")
        expected = bytearray(data); expected[:16] = after[:16]
        for offset in OFFSETS:
            expected[offset + 0x4c:offset + 0x50] = after[offset + 0x4c:offset + 0x50]
        for offset in OFFSETS[1:6]:
            for at, size in [(0x74, 4), (0x8a, 1), (0x8c, 1)]:
                expected[offset + at:offset + at + size] = after[offset + at:offset + at + size]
        if after != expected:
            raise AssertionError("Fight Settings changed unmodeled object fields")
        expected_static = bytearray(static)
        settings = []
        for n, address in enumerate(SETTINGS):
            at, size = address - 0x801a5bf8, 1 if n in (1, 2) else 4
            expected_static[at:at + size] = static_after[at:at + size]
            settings.append(static_after[at] if size == 1 else struct.unpack_from(">I", static_after, at)[0])
        if static_after != expected_static:
            raise AssertionError("Fight Settings changed unmodeled settings bytes")
        return pack({**state, "navigation": navigation_words(after), "frontend": front[16:-16], "settings": settings,
                     "heights": [struct.unpack_from(">I", after, o + 0x74)[0] for o in OFFSETS[1:6]],
                     "suffixes": [after[o + 0x8a] for o in OFFSETS[1:6]],
                     "selectors": [after[o + 0x8c] for o in OFFSETS[1:6]]}), destination, self.effects


class NativeFight:
    def __init__(self, executable):
        self.process = subprocess.Popen([str(executable), "--serve-fight-settings"], stdin=subprocess.PIPE,
                                        stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                        creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))

    def call(self, op, state):
        self.process.stdin.write(struct.pack(">I", op) + pack(state)); self.process.stdin.flush()
        header = self.process.stdout.read(12)
        if len(header) != 12: raise AssertionError("Incomplete native Fight Settings header")
        status, destination, count = struct.unpack(">3I", header)
        if count > 40: raise AssertionError("Unexpected Fight Settings effect count")
        data = self.process.stdout.read(STATE_BYTES)
        effects = [list(struct.unpack(">3I", self.process.stdout.read(12))) for _ in range(count)]
        if len(data) != STATE_BYTES: raise AssertionError("Incomplete native Fight Settings state")
        return status, data, destination, effects

    def close(self):
        self.process.stdin.close(); self.process.wait(timeout=5)
        if self.process.returncode: raise AssertionError(f"Fight Settings server exited with {self.process.returncode}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--native-exe", type=Path, required=True); args = parser.parse_args()
    report_path = ROOT / "build/pc/fight-settings-verification.json"; begin_report(report_path)
    executable, _, sha256 = validate_native_build(args.native_exe)
    initialized = FightTrace(); trace, native = LogicTrace(initialized), NativeFight(executable)
    rng = random.Random(0xFE2260C); counts = [0, 0]; destinations, effects_count = {}, 0
    digest = hashlib.sha256()

    def fixture(selection=1, policy=0):
        nav = navigation_words(initialized.initial_fight); nav[:4] = [selection] * 4; nav[6] = policy
        for n in range(8): nav[7 + n * 6 + 3] = int(n == selection)
        front = bytearray(rng.randbytes(0x600)); struct.pack_into(">I", front, 0x5c, 0)
        records = initialized.records()
        return {"navigation": nav, "frontend": bytes(front), "pressed": [0] * 4, "language": 0,
                "heights": [s["height_bits"] for s in records[1:6]], "suffixes": [s["suffix"] for s in records[1:6]],
                "selectors": [1] * 5, "settings": [90, 3, 1, 1, 1]}

    def compare(op, state):
        nonlocal effects_count
        expected = trace.call(op, state); status, data, destination, effects = native.call(op, state)
        if status or (data, destination, effects) != expected:
            (report_path.parent / "fight-settings-failure.json").write_text(json.dumps({
                "op": op, "status": status, "input_hex": pack(state).hex(), "expected_hex": expected[0].hex(),
                "actual_hex": data.hex(), "expected_destination": expected[1], "actual_destination": destination,
                "expected_effects": expected[2], "actual_effects": effects}, indent=2))
            raise AssertionError("Fight Settings differs; see fight-settings-failure.json")
        counts[op] += 1; effects_count += len(effects); destinations[str(destination)] = destinations.get(str(destination), 0) + 1
        digest.update(struct.pack(">I", op) + pack(state) + data + struct.pack(">I", destination)); return unpack(data)

    rejected = 0
    try:
        for language in range(6):
            for time in (60, 90, 120, EMPTY, 0, 1, 0x80000000):
                for rounds in (0, 1, 3, 5, 255):
                    for difficulty in (0, 1, 2, 3, 255):
                        state = fixture(); state["language"] = language
                        state["settings"] = [time, rounds, difficulty, rng.choice([0, 1, EMPTY]), rng.choice([0, 1, EMPTY])]
                        state["selectors"] = [rng.randrange(256) for _ in range(5)]
                        state["suffixes"] = [rng.randrange(256) for _ in range(5)]
                        compare(0, state)
        for selection in range(8):
            for player in range(4):
                for mask in range(64):
                    for policy in (0, 1):
                        state = fixture(selection, policy); state["pressed"][player] = mask << 1; compare(1, state)
        for n in range(5):
            for value in range(256):
                for key in (1, 3, 4):
                    state = fixture(n + 1); state["selectors"][n] = value
                    state["pressed"][0] = 1 << key; compare(1, state)
        for busy in (1, EMPTY):
            state = fixture(); front = bytearray(state["frontend"]); struct.pack_into(">I", front, 0x5c, busy)
            state["frontend"] = bytes(front); state["pressed"] = [EMPTY] * 4; compare(1, state)
        for trial in range(256):
            state = fixture(6); state["selectors"] = [rng.randrange(256) for _ in range(5)]
            state["settings"] = [rng.getrandbits(32), rng.randrange(256), rng.randrange(256), rng.getrandbits(32), rng.getrandbits(32)]
            state["pressed"][trial & 3] = 1 << 1; compare(1, state)
        for trial in range(16):
            state = compare(0, fixture(1, trial & 1))
            for step in range(64):
                state["pressed"] = [rng.choice([0, 1 << 6, 1 << 5, 1 << 2, 1 << 1, 1 << 3, 1 << 4]) for _ in range(4)]
                state = compare(1, state)
                if state["navigation"][0] == 6 and state["pressed"][0] & 2: state = compare(0, state)
        for field, at, value in [("navigation", 0, 8), ("navigation", 4, EMPTY), ("navigation", 5, 3),
                                  ("navigation", 7 + 1 * 6 + 4, 1), ("selectors", 0, 256),
                                  ("suffixes", 2, 256), ("settings", 1, 256)]:
            state = fixture(); state[field][at] = value
            status, data, destination, effects = native.call(1, state)
            if status != 1 or data != pack(state) or destination or effects: raise AssertionError("Fight Settings malformed state was not rejected atomically")
            rejected += 1
    finally: native.close()
    asset = ROOT / "game/assets/files/GFX/FE/fight_settings.bin"; asset.write_bytes(fight_bytes(initialized)); asset_root = asset.parents[2]
    info = json.loads(run(executable, "--fight-settings-info", asset_root))
    if info != {"navigation_hex": struct.pack(">67I", *navigation_words(initialized.initial_fight)).hex(),
                "labels": [label_bytes(s).hex() for s in initialized.records()]}:
        raise AssertionError("Native Fight Settings construction records differ")
    rejected_assets = 0
    with tempfile.TemporaryDirectory(prefix="wotw-fight-") as temporary:
        fixture_root = Path(temporary)
        for relative in ("GFX/SFX/FONT.gmf", "GFX/SFX/font_metrics.bin", "GFX/FE/BG1.gmf", "GFX/FE/FE.gmf", "GFX/FE/frontend_text.bin", "GFX/FE/options_menu.bin"):
            target = fixture_root / relative; target.parent.mkdir(parents=True, exist_ok=True); shutil.copyfile(asset_root / relative, target)
        target = fixture_root / "GFX/FE/fight_settings.bin"; good = asset.read_bytes()
        bad = [good[:-1], good + b"x", b"BAD!" + good[4:], good[:20] + struct.pack(">I", 8) + good[24:]]
        cyclic = bytearray(good); struct.pack_into(">I", cyclic, 20 + (7 + 1 * 6 + 4) * 4, 1); bad.append(bytes(cyclic))
        bad += [good[:288] + b"\xff\xff" + good[290:], good[:304] + bytes.fromhex("7fc00000") + good[308:]]
        for data in bad:
            target.write_bytes(data); run(executable, "--fight-settings-info", fixture_root, expected_code=47); rejected_assets += 1
    render_cases, rendered_quads, composite_pixels = 0, 0, 0; atlases = []
    for name in (*LABELS, "HILI", "HIL2"):
        width, _, pixels = read_png(report_path.parent / f"frontend-atlas-{name}.png"); atlases.append((width, pixels))
    _, _, background = read_png(report_path.parent / "BG1.png"); frame_hashes = []
    for language in range(6):
        for number, selection in enumerate(range(1, 7)):
            frames = (1, 2, 16, 40, 41, 80)[number]; alternate = bool((language + number) & 1)
            for frame in range(frames): quads = initialized.frame(selection, language, reset=frame == 0, alternate=alternate)
            output = json.loads(run(executable, "--layout-fight-settings-frame", asset_root, language, frames, selection + int(alternate) * 10))
            scale = struct.unpack(">I", initialized.cpu.mem_read(FIGHT + OFFSETS[selection] + 0x78, 4))[0]
            if output != {"quads": quads, "scale_bits": scale, "animation_hex": initialized.animation_bytes().hex()}:
                (report_path.parent / "fight-settings-render-failure.json").write_text(json.dumps({"language": language, "selection": selection, "frames": frames, "expected_quads": quads, "actual": output}, indent=2))
                raise AssertionError("Fight Settings rendering differs")
            render_cases += 1; rendered_quads += len(quads)
            if number == language:
                png = report_path.parent / f"fight-settings-frame-{language}.png"
                run(executable, "--export-fight-settings-frame", asset_root, language, frames, selection + int(alternate) * 10, png)
                w, h, pixels = read_png(png)
                if (w, h) != (640, 480) or pixels != raster(quads, atlases, background): raise AssertionError("Fight Settings composite differs")
                composite_pixels += 640 * 480; frame_hashes.append(hashlib.sha256(pixels).hexdigest())
    capture = report_path.parent / "fight-settings-window.png"; run(executable, "--fight-settings-test", asset_root, capture)
    if read_png(capture)[:2] != (760, 620): raise AssertionError("Fight Settings window dimensions differ")
    sources = ["tools/verify_fight_settings.py", "tools/trace_fight_settings.py", "tools/trace_frontend.py", "tools/trace_fonts.py", "tools/ppc_harness.py", "tools/native_pc.py", "tools/dol.py", "tools/verify_frontend.py", "tools/verify_fonts.py", "tools/verify_textures.py"]
    report = {"status": "passed", "dol_sha1": initialized.dol.sha1, "executable_sha256": sha256,
              "source_sha256": {p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest() for p in sources},
              "data": {"path": "GFX/FE/fight_settings.bin", "sha256": hashlib.sha256(asset.read_bytes()).hexdigest()},
              "entry_cases": counts[0], "process_cases": counts[1], "total_calls": sum(counts),
              "destination_counts": destinations, "boundary_effects_compared": effects_count, "stateful_steps": 1024,
              "malformed_cases_rejected": rejected, "malformed_assets_rejected": rejected_assets,
              "render_cases": render_cases, "render_quads_compared": rendered_quads, "composite_pixels_compared": composite_pixels,
              "composite_sha256": frame_hashes, "window_verified": True, "comparison_sha256": digest.hexdigest(),
              "scope": "Original construction records, entry/process logic, full object/frontend/settings bytes, ordered input/sound boundaries, six-language rendering and PC raster; Win32 confirm/cancel/reentry; session settings only, original fades, rumble hardware and gameplay pending"}
    report_path.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({k: report[k] for k in ("status", "entry_cases", "process_cases", "boundary_effects_compared", "render_cases", "render_quads_compared", "composite_pixels_compared")}, indent=2))


if __name__ == "__main__": main()
