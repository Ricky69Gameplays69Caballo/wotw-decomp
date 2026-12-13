"""Verify original Options control logic, graph, rendering and native integration."""
import argparse
import copy
import hashlib
import json
import random
import struct
import subprocess
import shutil
import tempfile
from pathlib import Path
from native_pc import validate_native_build
from ppc_harness import PowerPCMachine, ROOT, begin_report
from trace_options import OptionsTrace, OPTIONS, OFFSETS, navigation_words, options_bytes
from trace_frontend import label_bytes
from trace_fonts import GLOBAL, LABELS
from verify_textures import run, read_png
from verify_frontend import raster
from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import UC_PPC_REG_3, UC_PPC_REG_PC, UC_PPC_REG_LR

EMPTY = 0xffffffff
INPUT, FRONT = 0x81250000, 0x81280000
STATE_BYTES = 1820


def pack(state):
    return struct.pack(">67I", *state["navigation"]) + state["frontend"] + struct.pack(">4I", *state["pressed"])


def unpack(data):
    return {"navigation": list(struct.unpack_from(">67I", data)), "frontend": data[268:1804],
            "pressed": list(struct.unpack_from(">4I", data, 1804))}


def pointer(index):
    return 0 if index == EMPTY else OPTIONS + OFFSETS[index]


class LogicTrace:
    def __init__(self, initialized):
        self.machine = PowerPCMachine(initialized.dol, {"process": (0x80021e58, "gpr")})
        self.cpu, self.initial = self.machine.cpu, initialized.entered_options
        self.cpu.hook_add(UC_HOOK_CODE, self.hook)

    def reg(self, n):
        return self.cpu.reg_read(UC_PPC_REG_3 + n - 3)

    def finish(self, value=0):
        self.cpu.reg_write(UC_PPC_REG_3, value)
        self.cpu.reg_write(UC_PPC_REG_PC, self.cpu.reg_read(UC_PPC_REG_LR))

    def hook(self, cpu, pc, size, user):
        if pc == 0x8000650c:
            player, key = self.reg(5), self.reg(4)
            if self.reg(3) != INPUT or player >= 4 or key not in (1, 2, 5, 6):
                raise AssertionError("Unexpected Options input query")
            self.effects.append([4, player, key])
            self.finish(bool(self.state["pressed"][player] & (1 << key)))
        elif pc == 0x8007aaac:
            self.effects.append([5, self.reg(4), 0]); self.finish()

    def call(self, state):
        self.state, self.effects = state, []
        nav = state["navigation"]; data = bytearray(self.initial)
        struct.pack_into(">7I", data, 0, *[pointer(v) for v in nav[:6]], nav[6])
        for n, offset in enumerate(OFFSETS):
            flags = nav[7 + n * 6:13 + n * 6]
            for at, value in zip((0x44, 0x48, 0x50, 0x4c, 0x68, 0x6c), flags):
                struct.pack_into(">I", data, offset + at, pointer(value) if at >= 0x68 else value)
        self.cpu.mem_write(OPTIONS - 16, b"\xa5" * 16 + bytes(data) + b"\x5a" * 16)
        self.cpu.mem_write(FRONT - 16, b"\xaa" * 16 + state["frontend"] + b"\x55" * 16)
        glob = bytearray(b"\x6b" * 0x2d900)
        for at, value in [(0x4fc, INPUT), (0x518, FRONT), (0x2d894, 0x81290000)]:
            struct.pack_into(">I", glob, at, value)
        self.cpu.mem_write(GLOBAL, bytes(glob))
        self.cpu.mem_write(0x801a5b44, struct.pack(">I", GLOBAL))
        destination = self.machine.call("process", OPTIONS)
        full = bytes(self.cpu.mem_read(OPTIONS - 16, 0x6d8)); after = full[16:-16]
        front = bytes(self.cpu.mem_read(FRONT - 16, 0x620))
        if full[:16] != b"\xa5" * 16 or full[-16:] != b"\x5a" * 16 or front[:16] != b"\xaa" * 16 or front[-16:] != b"\x55" * 16:
            raise AssertionError("Options original exceeded object bounds")
        if bytes(self.cpu.mem_read(GLOBAL, len(glob))) != glob:
            raise AssertionError("Options original changed unmodeled game-global fields")
        expected = bytearray(data)
        expected[:16] = after[:16]
        for offset in OFFSETS:
            expected[offset + 0x4c:offset + 0x50] = after[offset + 0x4c:offset + 0x50]
        if after != expected:
            raise AssertionError("Options original changed unmodeled object fields")
        return pack({**state, "navigation": navigation_words(after), "frontend": front[16:-16]}), destination, self.effects


class NativeOptions:
    def __init__(self, executable):
        self.process = subprocess.Popen([str(executable), "--serve-options-menu"], stdin=subprocess.PIPE,
                                        stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                        creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))

    def call(self, state):
        self.process.stdin.write(pack(state)); self.process.stdin.flush()
        header = self.process.stdout.read(12)
        if len(header) != 12:
            raise AssertionError("Incomplete native Options header")
        status, destination, count = struct.unpack(">3I", header)
        if count > 32:
            raise AssertionError("Unexpected Options effect count")
        data = self.process.stdout.read(STATE_BYTES)
        effects = [list(struct.unpack(">3I", self.process.stdout.read(12))) for _ in range(count)]
        if len(data) != STATE_BYTES:
            raise AssertionError("Incomplete native Options state")
        return status, data, destination, effects

    def close(self):
        self.process.stdin.close(); self.process.wait(timeout=5)
        if self.process.returncode:
            raise AssertionError(f"Options server exited with {self.process.returncode}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--native-exe", type=Path, required=True)
    args = parser.parse_args()
    report_path = ROOT / "build/pc/options-menu-verification.json"; begin_report(report_path)
    executable, _, sha256 = validate_native_build(args.native_exe)
    initialized = OptionsTrace(); trace, native = LogicTrace(initialized), NativeOptions(executable)
    rng = random.Random(0xFE21E58); counts, destinations, effects_count = 0, {}, 0
    digest = hashlib.sha256()

    def fixture(selection=1, policy=0, full=False):
        nav = navigation_words(initialized.entered_options)
        nav[:4] = [selection] * 4; nav[6] = policy
        if full:
            order = list(range(10)); rng.shuffle(order); nav[4:6] = [order[0], order[-1]]
            for i, n in enumerate(order):
                nav[7 + n * 6 + 4:13 + n * 6] = [order[i + 1] if i < 9 else EMPTY, order[i - 1] if i else EMPTY]
        for n in range(10):
            nav[7 + n * 6 + 3] = int(n == selection)
        front = bytearray(rng.randbytes(0x600)); struct.pack_into(">I", front, 0x5c, 0)
        return {"navigation": nav, "frontend": bytes(front), "pressed": [0] * 4}

    def compare(state):
        nonlocal counts, effects_count
        expected = trace.call(state); status, data, destination, effects = native.call(state)
        if status or (data, destination, effects) != expected:
            (report_path.parent / "options-menu-failure.json").write_text(json.dumps({
                "status": status, "input_hex": pack(state).hex(), "expected_hex": expected[0].hex(),
                "actual_hex": data.hex(), "expected_destination": expected[1], "actual_destination": destination,
                "expected_effects": expected[2], "actual_effects": effects}, indent=2))
            raise AssertionError("Options differs; see options-menu-failure.json")
        counts += 1; effects_count += len(effects); destinations[str(destination)] = destinations.get(str(destination), 0) + 1
        digest.update(pack(state) + data + struct.pack(">I", destination))
        return unpack(data)

    rejected = 0
    try:
        for selection in range(10):
            for player in range(4):
                for mask in range(16):
                    for policy in (0, 1):
                        state = fixture(selection, policy, True)
                        state["pressed"][player] = sum(1 << key for bit, key in enumerate((6, 5, 2, 1)) if mask & (1 << bit))
                        compare(state)
        for busy in (1, EMPTY):
            for player in range(4):
                state = fixture(); front = bytearray(state["frontend"])
                struct.pack_into(">I", front, 0x5c, busy); state["frontend"] = bytes(front)
                state["pressed"][player] = EMPTY; compare(state)
        for trial in range(1000):
            state = fixture(rng.randrange(10), trial & 1, True)
            state["navigation"][:4] = [rng.randrange(10) for _ in range(4)]
            for n in range(10):
                state["navigation"][7 + n * 6:11 + n * 6] = [rng.choice([0, 1, EMPTY]) for _ in range(4)]
            state["pressed"] = [rng.getrandbits(32) for _ in range(4)]; compare(state)
        for trial in range(16):
            state = fixture(1, trial & 1)
            for step in range(64):
                state["pressed"] = [rng.choice([0, 1 << 6, 1 << 5, 1 << 2, 1 << 1]) for _ in range(4)]
                state = compare(state)
        for at, value in [(0, 10), (4, EMPTY), (5, 3), (7 + 0 * 6 + 4, 10),
                          (7 + 1 * 6 + 4, 1), (7 + 6 * 6 + 5, 0)]:
            state = fixture(); state["navigation"][at] = value
            status, data, destination, effects = native.call(state)
            if status != 1 or data != pack(state) or destination or effects:
                raise AssertionError("Native Options did not reject malformed graph atomically")
            rejected += 1
    finally:
        native.close()
    asset = ROOT / "game/assets/files/GFX/FE/options_menu.bin"
    asset.write_bytes(options_bytes(initialized))
    asset_root = asset.parents[2]
    info = json.loads(run(executable, "--options-info", asset_root))
    expected_info = {"navigation_hex": struct.pack(">67I", *navigation_words(initialized.entered_options)).hex(),
                     "labels": [label_bytes(spec).hex() for spec in initialized.records(True)]}
    if info != expected_info:
        raise AssertionError("Native Options records/graph differ from original initialization")
    rejected_assets = 0
    with tempfile.TemporaryDirectory(prefix="wotw-options-") as temporary:
        fixture_root = Path(temporary)
        for relative in ("GFX/SFX/FONT.gmf", "GFX/SFX/font_metrics.bin", "GFX/FE/BG1.gmf", "GFX/FE/FE.gmf", "GFX/FE/frontend_text.bin"):
            target = fixture_root / relative; target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(asset_root / relative, target)
        target = fixture_root / "GFX/FE/options_menu.bin"; good = asset.read_bytes()
        bad_files = [good[:-1], good + b"x", b"BAD!" + good[4:], good[:20] + struct.pack(">I", 10) + good[24:]]
        cyclic = bytearray(good); struct.pack_into(">I", cyclic, 20 + (7 + 1 * 6 + 4) * 4, 1); bad_files.append(bytes(cyclic))
        bad_files += [good[:288] + b"\xff\xff" + good[290:], good[:304] + bytes.fromhex("7fc00000") + good[308:]]
        for bad in bad_files:
            target.write_bytes(bad); run(executable, "--options-info", fixture_root, expected_code=46); rejected_assets += 1
    # Complete original control render chain, including button color reset and footer order.
    render_cases, rendered_quads, composite_pixels = 0, 0, 0
    atlases = []
    for name in (*LABELS, "HILI", "HIL2"):
        width, _, pixels = read_png(report_path.parent / f"frontend-atlas-{name}.png")
        atlases.append((width, pixels))
    _, _, background = read_png(report_path.parent / "BG1.png")
    frame_hashes = []
    for language in range(6):
        for number, selection in enumerate((1, 6, 2, 5, 4, 8)):
            frames = (1, 2, 16, 40, 41, 80)[number]
            alternate = bool((language + number) & 1)
            for frame in range(frames):
                quads = initialized.frame(selection, language, reset=frame == 0, alternate=alternate)
            output = json.loads(run(executable, "--layout-options-frame", asset_root, language, frames, selection + int(alternate) * 10))
            expected_scale = struct.unpack(">I", initialized.cpu.mem_read(OPTIONS + OFFSETS[selection] + 0x78, 4))[0]
            if output != {"quads": quads, "scale_bits": expected_scale, "animation_hex": initialized.animation_bytes().hex()}:
                (report_path.parent / "options-render-failure.json").write_text(json.dumps({"language": language,
                    "selection": selection, "frames": frames, "expected_quads": quads, "actual": output}, indent=2))
                raise AssertionError("Options render differs; see options-render-failure.json")
            render_cases += 1; rendered_quads += len(quads)
            if number == language:
                png = report_path.parent / f"options-frame-{language}.png"
                run(executable, "--export-options-frame", asset_root, language, frames, selection + int(alternate) * 10, png)
                w, h, pixels = read_png(png)
                if (w, h) != (640, 480) or pixels != raster(quads, atlases, background):
                    raise AssertionError("Options composite differs from original ordered draws with PC raster policy")
                composite_pixels += 640 * 480; frame_hashes.append(hashlib.sha256(pixels).hexdigest())
    capture = report_path.parent / "options-window.png"
    run(executable, "--options-menu-test", asset_root, capture)
    w, h, pixels = read_png(capture)
    if (w, h) != (760, 620):
        raise AssertionError("Options window has unexpected client dimensions")
    sources = ["tools/verify_options_menu.py", "tools/trace_options.py", "tools/trace_frontend.py", "tools/trace_fonts.py",
               "tools/ppc_harness.py", "tools/native_pc.py", "tools/dol.py", "tools/verify_frontend.py",
               "tools/verify_fonts.py", "tools/verify_textures.py"]
    report = {"status": "passed", "dol_sha1": initialized.dol.sha1, "executable_sha256": sha256,
              "source_sha256": {p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest() for p in sources},
              "data": {"path": "GFX/FE/options_menu.bin", "sha256": hashlib.sha256(asset.read_bytes()).hexdigest()},
              "process_calls": counts, "destination_counts": destinations, "boundary_effects_compared": effects_count,
              "stateful_steps": 1024, "malformed_cases_rejected": rejected,
              "malformed_assets_rejected": rejected_assets,
              "render_cases": render_cases, "render_quads_compared": rendered_quads,
              "composite_pixels_compared": composite_pixels, "composite_sha256": frame_hashes, "window_verified": True,
              "comparison_sha256": digest.hexdigest(), "original_chain_offsets": [hex(OFFSETS[n]) for n in (0, 9, 1, 6, 2, 5, 4, 8)],
              "scope": "Original initialization-derived records; process logic, full frontend/object state, ordered key/sound boundaries and control-chain rendering; PC raster sampling; mode/Options keyboard transitions tested, original frontend fade transition and child screens remain unfinished"}
    report_path.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({k: report[k] for k in ("status", "process_calls", "destination_counts", "boundary_effects_compared", "render_cases", "render_quads_compared", "composite_pixels_compared", "malformed_assets_rejected")}, indent=2))


if __name__ == "__main__":
    main()
