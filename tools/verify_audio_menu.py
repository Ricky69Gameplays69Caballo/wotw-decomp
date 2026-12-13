"""Compare Audio entry/input, sound-manager volumes and rendering with PowerPC."""
import argparse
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
from trace_audio_menu import AudioTrace, AUDIO, OFFSETS, SETTINGS, navigation_words, audio_bytes
from trace_frontend import label_bytes
from trace_fonts import GLOBAL, LABELS, float_bits
from verify_textures import run, read_png
from verify_frontend import raster
from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import UC_PPC_REG_3, UC_PPC_REG_PC, UC_PPC_REG_LR, UC_PPC_REG_FPR1

EMPTY = 0xffffffff
INPUT, FRONT, SOUND = 0x81250000, 0x81280000, 0x81290000
STATE_BYTES = 1852


def pack(state):
    return (struct.pack(">67I", *state["navigation"]) + state["frontend"] +
            struct.pack(">12I", *state["selectors"], *state["suffixes"], *state["settings"],
                        *state["runtime"], *state["pressed"]))


def unpack(data):
    w = struct.unpack_from(">12I", data, 1804)
    return {"navigation": list(struct.unpack_from(">67I", data)), "frontend": data[268:1804],
            **{k: list(w[n:n + 2]) for k, n in [("selectors", 0), ("suffixes", 2), ("settings", 4), ("runtime", 6)]},
            "pressed": list(w[8:])}


def pointer(index): return 0 if index == EMPTY else AUDIO + OFFSETS[index]


class LogicTrace:
    def __init__(self, initialized):
        functions = {"entry": (0x80022b34, None), "process": (0x80022e38, "gpr"), "volumes": (0x8007ad0c, None)}
        self.machine = PowerPCMachine(initialized.dol, functions)
        self.cpu, self.initial = self.machine.cpu, initialized.initial_audio
        self.cpu.hook_add(UC_HOOK_CODE, self.hook)

    def reg(self, n): return self.cpu.reg_read(UC_PPC_REG_3 + n - 3)

    def fpr_bits(self, n):
        value = struct.unpack(">d", struct.pack(">Q", self.cpu.reg_read(UC_PPC_REG_FPR1 + n - 1)))[0]
        return float_bits(value)

    def finish(self, value=0):
        self.cpu.reg_write(UC_PPC_REG_3, value)
        self.cpu.reg_write(UC_PPC_REG_PC, self.cpu.reg_read(UC_PPC_REG_LR))

    def hook(self, cpu, pc, size, user):
        if pc == 0x8000650c:
            player, key = self.reg(5), self.reg(4)
            if self.reg(3) != INPUT or player >= 4 or key not in range(1, 7): raise AssertionError("Unexpected Audio input query")
            self.effects.append([4, player, key]); self.finish(bool(self.state["pressed"][player] & (1 << key)))
        elif pc == 0x8007aaac:
            if self.reg(3) != SOUND: raise AssertionError("Unexpected Audio sound manager")
            self.effects.append([5, self.reg(4), 0]); self.finish()
        elif pc == 0x8007ad0c:
            if self.reg(3) != SOUND: raise AssertionError("Unexpected volume object")
            self.effects.append([6, self.fpr_bits(2), self.fpr_bits(1)])  # Execute the original setter.
        elif pc in (0x800bfa78, 0x800bf40c):
            self.effects.append([7 if pc == 0x800bfa78 else 8, self.fpr_bits(1), 0]); self.finish()

    def call(self, op, state):
        self.state, self.effects = state, []
        nav = state["navigation"]; data = bytearray(self.initial)
        struct.pack_into(">7I", data, 0, *[pointer(v) for v in nav[:6]], nav[6])
        for n, offset in enumerate(OFFSETS):
            flags = nav[7 + n * 6:13 + n * 6]
            for at, value in zip((0x44, 0x48, 0x50, 0x4c, 0x68, 0x6c), flags):
                struct.pack_into(">I", data, offset + at, pointer(value) if at >= 0x68 else value)
        for n, offset in enumerate(OFFSETS[1:3]):
            data[offset + 0x8a] = state["suffixes"][n]; data[offset + 0x8c] = state["selectors"][n]
        self.cpu.mem_write(AUDIO - 16, b"\xa5" * 16 + bytes(data) + b"\x5a" * 16)
        self.cpu.mem_write(FRONT - 16, b"\xaa" * 16 + state["frontend"] + b"\x55" * 16)
        glob = bytearray(b"\x6b" * 0x2d900)
        for at, value in [(0x4fc, INPUT), (0x518, FRONT), (0x2d894, SOUND)]: struct.pack_into(">I", glob, at, value)
        self.cpu.mem_write(GLOBAL, bytes(glob)); self.cpu.mem_write(0x801a5b44, struct.pack(">I", GLOBAL))
        self.cpu.mem_write(SETTINGS[0] - 16, b"\x71" * 16 + struct.pack(">2I", *state["settings"]) + b"\x72" * 16)
        sound = struct.pack(">2I", *state["runtime"]) + b"\x73" * 56
        self.cpu.mem_write(SOUND - 16, b"\xa3" * 16 + sound + b"\x3a" * 16)
        destination = 8
        if op == 0: self.machine.call("entry", AUDIO)
        elif op == 1: destination = self.machine.call("process", AUDIO)
        else:
            for n, bits in [(1, state["settings"][1]), (2, state["settings"][0])]:
                value = struct.unpack(">f", struct.pack(">I", bits))[0]
                self.cpu.reg_write(UC_PPC_REG_FPR1 + n - 1, struct.unpack(">Q", struct.pack(">d", value))[0])
            self.machine.call("volumes", SOUND)
        full = bytes(self.cpu.mem_read(AUDIO - 16, 0x408)); after = full[16:-16]
        front = bytes(self.cpu.mem_read(FRONT - 16, 0x620)); saved = bytes(self.cpu.mem_read(SETTINGS[0] - 16, 40))
        engine = bytes(self.cpu.mem_read(SOUND - 16, 96))
        if full[:16] != b"\xa5" * 16 or full[-16:] != b"\x5a" * 16 or front[:16] != b"\xaa" * 16 or front[-16:] != b"\x55" * 16:
            raise AssertionError("Audio original exceeded object bounds")
        if saved[:16] != b"\x71" * 16 or saved[-16:] != b"\x72" * 16 or engine[:16] != b"\xa3" * 16 or engine[-16:] != b"\x3a" * 16 or engine[24:-16] != sound[8:]:
            raise AssertionError("Audio original changed unmodeled configuration/sound fields")
        if bytes(self.cpu.mem_read(GLOBAL, len(glob))) != glob: raise AssertionError("Audio changed unmodeled game-global fields")
        expected = bytearray(data); expected[:16] = after[:16]
        for offset in OFFSETS: expected[offset + 0x4c:offset + 0x50] = after[offset + 0x4c:offset + 0x50]
        for offset in OFFSETS[1:3]:
            for at in (0x8a, 0x8c): expected[offset + at] = after[offset + at]
        if after != expected: raise AssertionError("Audio changed unmodeled object fields")
        return pack({**state, "navigation": navigation_words(after), "frontend": front[16:-16],
                     "selectors": [after[o + 0x8c] for o in OFFSETS[1:3]], "suffixes": [after[o + 0x8a] for o in OFFSETS[1:3]],
                     "settings": list(struct.unpack(">2I", saved[16:24])), "runtime": list(struct.unpack(">2I", engine[16:24]))}), destination, self.effects


class NativeAudio:
    def __init__(self, executable):
        self.process = subprocess.Popen([str(executable), "--serve-audio-menu"], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                        stderr=subprocess.PIPE, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))

    def call(self, op, state):
        self.process.stdin.write(struct.pack(">I", op) + pack(state)); self.process.stdin.flush()
        header = self.process.stdout.read(12)
        if len(header) != 12: raise AssertionError("Incomplete Audio header")
        status, destination, count = struct.unpack(">3I", header)
        if count > 64: raise AssertionError("Unexpected Audio effect count")
        data = self.process.stdout.read(STATE_BYTES)
        effects = [list(struct.unpack(">3I", self.process.stdout.read(12))) for _ in range(count)]
        if len(data) != STATE_BYTES: raise AssertionError("Incomplete Audio state")
        return status, data, destination, effects

    def close(self):
        self.process.stdin.close(); self.process.wait(timeout=5)
        if self.process.returncode: raise AssertionError(f"Audio server exited with {self.process.returncode}")


def main():
    parser = argparse.ArgumentParser(description=__doc__); parser.add_argument("--native-exe", type=Path, required=True); args = parser.parse_args()
    report_path = ROOT / "build/pc/audio-menu-verification.json"; begin_report(report_path)
    executable, _, sha256 = validate_native_build(args.native_exe)
    initialized = AudioTrace(); trace, native = LogicTrace(initialized), NativeAudio(executable)
    rng = random.Random(0xFE22E38); counts = [0, 0, 0]; destinations, effects_count = {}, 0; digest = hashlib.sha256()

    def fixture(selection=1, policy=0):
        nav = navigation_words(initialized.initial_audio); nav[:4] = [selection] * 4; nav[6] = policy
        for n in range(5): nav[7 + n * 6 + 3] = int(n == selection)
        front = bytearray(rng.randbytes(0x600)); struct.pack_into(">I", front, 0x5c, 0)
        return {"navigation": nav, "frontend": bytes(front), "pressed": [0] * 4, "selectors": [8, 8],
                "suffixes": [103, 103], "settings": [float_bits(0.8)] * 2, "runtime": [float_bits(0.37), float_bits(0.63)]}

    def compare(op, state):
        nonlocal effects_count
        expected = trace.call(op, state); status, data, destination, effects = native.call(op, state)
        if status or (data, destination, effects) != expected:
            (report_path.parent / "audio-menu-failure.json").write_text(json.dumps({"op": op, "status": status, "input_hex": pack(state).hex(),
                "expected_hex": expected[0].hex(), "actual_hex": data.hex(), "expected_destination": expected[1], "actual_destination": destination,
                "expected_effects": expected[2], "actual_effects": effects}, indent=2))
            raise AssertionError("Audio differs; see audio-menu-failure.json")
        counts[op] += 1; effects_count += len(effects); destinations[str(destination)] = destinations.get(str(destination), 0) + 1
        digest.update(struct.pack(">I", op) + pack(state) + data + struct.pack(">I", destination)); return unpack(data)

    rejected = 0
    try:
        volume_bits = {float_bits(n / 10) for n in range(11)} | {0, 0x80000000, 1, 0x3f800000}
        for n in range(10):
            edge = float_bits((n + 0.5) / 10); volume_bits.update(range(edge - 4, edge + 5))
        volume_bits.update(float_bits(rng.random()) for _ in range(256))
        for bits in sorted(volume_bits):
            for row in range(2):
                state = fixture(); state["settings"][row] = bits; state["suffixes"] = [rng.randrange(256), rng.randrange(256)]; compare(0, state)
        for selection in range(5):
            for player in range(4):
                for mask in range(64):
                    for policy in (0, 1):
                        state = fixture(selection, policy); state["pressed"][player] = mask << 1; compare(1, state)
        for music in range(11):
            for effects in range(11):
                for row in (1, 2, 3):
                    for keys in (0, 2, 4, 8, 16, 24):
                        state = fixture(row); state["selectors"] = [music, effects]; state["pressed"][0] = keys; compare(1, state)
        for busy in (1, EMPTY):
            state = fixture(); front = bytearray(state["frontend"]); struct.pack_into(">I", front, 0x5c, busy)
            state["frontend"] = bytes(front); state["pressed"] = [EMPTY] * 4; compare(1, state)
        for trial in range(16):
            state = compare(0, fixture(1, trial & 1))
            for step in range(64):
                state["pressed"] = [rng.choice([0, 2, 4, 8, 16, 32, 64, 24]) for _ in range(4)]
                state = compare(1, state)
                if state["pressed"][0] & 4: state = compare(0, state)
        gains = [0, 0x80000000, 1, float_bits(0.5), 0x3f800000, 0x3f800001, float_bits(-0.01), float_bits(1.1), 0x7f800000, 0xff800000, 0x7fc00000]
        for music in gains:
            for effects in gains:
                state = fixture(); state["settings"] = [music, effects]; compare(2, state)
        for field, at, value in [("navigation", 0, 5), ("navigation", 4, EMPTY), ("navigation", 5, 1),
                                  ("navigation", 7 + 1 * 6 + 4, 1), ("selectors", 0, 11), ("suffixes", 1, 256),
                                  ("settings", 0, 0x7fc00000), ("settings", 1, float_bits(-0.1)), ("settings", 0, float_bits(1.1))]:
            state = fixture(); state[field][at] = value; status, data, destination, effects = native.call(1, state)
            if status != 1 or data != pack(state) or destination or effects: raise AssertionError("Audio malformed state was not rejected atomically")
            rejected += 1
    finally: native.close()
    asset = ROOT / "game/assets/files/GFX/FE/audio_menu.bin"; asset.write_bytes(audio_bytes(initialized)); asset_root = asset.parents[2]
    info = json.loads(run(executable, "--audio-info", asset_root))
    if info != {"navigation_hex": struct.pack(">67I", *navigation_words(initialized.initial_audio)).hex(),
                "labels": [label_bytes(s).hex() for s in initialized.records()], "volume_suffixes": initialized.suffix_ids}:
        raise AssertionError("Audio construction records differ")
    rejected_assets = 0
    with tempfile.TemporaryDirectory(prefix="wotw-audio-") as temporary:
        fixture_root = Path(temporary)
        for relative in ("GFX/SFX/FONT.gmf", "GFX/SFX/font_metrics.bin", "GFX/FE/BG1.gmf", "GFX/FE/FE.gmf", "GFX/FE/frontend_text.bin", "GFX/FE/options_menu.bin", "GFX/FE/fight_settings.bin"):
            target = fixture_root / relative; target.parent.mkdir(parents=True, exist_ok=True); shutil.copyfile(asset_root / relative, target)
        target = fixture_root / "GFX/FE/audio_menu.bin"; good = asset.read_bytes()
        bad = [good[:-1], good + b"x", b"BAD!" + good[4:], good[:20] + struct.pack(">I", 5) + good[24:]]
        cyclic = bytearray(good); struct.pack_into(">I", cyclic, 20 + (7 + 1 * 6 + 4) * 4, 1); bad.append(bytes(cyclic))
        bad += [good[:288] + b"\xff\xff" + good[290:], good[:304] + bytes.fromhex("7fc00000") + good[308:], good[:-1] + b"x"]
        for data in bad:
            target.write_bytes(data); run(executable, "--audio-info", fixture_root, expected_code=48); rejected_assets += 1
    render_cases, rendered_quads, composite_pixels = 0, 0, 0; atlases = []
    for name in (*LABELS, "HILI", "HIL2"):
        width, _, pixels = read_png(report_path.parent / f"frontend-atlas-{name}.png"); atlases.append((width, pixels))
    _, _, background = read_png(report_path.parent / "BG1.png"); frame_hashes = []
    for language in range(6):
        for number in range(11):
            selection = 1 + number % 3; frames = (1, 2, 16, 40, 41, 80)[number % 6]; alternate = bool((language + number) & 1)
            for frame in range(frames): quads = initialized.frame(selection, language, reset=frame == 0, alternate=alternate, volumes=[number / 10, (10 - number) / 10])
            selection_text = f"{selection + int(alternate) * 10},{number},{10 - number}"
            output = json.loads(run(executable, "--layout-audio-frame", asset_root, language, frames, selection_text))
            scale = struct.unpack(">I", initialized.cpu.mem_read(AUDIO + OFFSETS[selection] + 0x78, 4))[0]
            if output != {"quads": quads, "scale_bits": scale, "animation_hex": initialized.animation_bytes().hex()}:
                (report_path.parent / "audio-render-failure.json").write_text(json.dumps({"language": language, "selection": selection, "frames": frames, "expected_quads": quads, "actual": output}, indent=2))
                raise AssertionError("Audio rendering differs")
            render_cases += 1; rendered_quads += len(quads)
            if number == language:
                png = report_path.parent / f"audio-frame-{language}.png"
                run(executable, "--export-audio-frame", asset_root, language, frames, selection_text, png); w, h, pixels = read_png(png)
                if (w, h) != (640, 480) or pixels != raster(quads, atlases, background): raise AssertionError("Audio composite differs")
                composite_pixels += 640 * 480; frame_hashes.append(hashlib.sha256(pixels).hexdigest())
    capture = report_path.parent / "audio-window.png"; run(executable, "--audio-menu-test", asset_root, capture)
    if read_png(capture)[:2] != (760, 620): raise AssertionError("Audio window dimensions differ")
    sources = ["tools/verify_audio_menu.py", "tools/trace_audio_menu.py", "tools/trace_frontend.py", "tools/trace_fonts.py", "tools/ppc_harness.py", "tools/native_pc.py", "tools/dol.py", "tools/verify_frontend.py", "tools/verify_fonts.py", "tools/verify_textures.py"]
    report = {"status": "passed", "dol_sha1": initialized.dol.sha1, "executable_sha256": sha256,
              "source_sha256": {p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest() for p in sources},
              "data": {"path": "GFX/FE/audio_menu.bin", "sha256": hashlib.sha256(asset.read_bytes()).hexdigest()},
              "entry_cases": counts[0], "process_cases": counts[1], "volume_setter_cases": counts[2], "total_calls": sum(counts),
              "destination_counts": destinations, "boundary_effects_compared": effects_count, "stateful_steps": 1024,
              "malformed_cases_rejected": rejected, "malformed_assets_rejected": rejected_assets,
              "render_cases": render_cases, "render_quads_compared": rendered_quads, "composite_pixels_compared": composite_pixels,
              "composite_sha256": frame_hashes, "window_verified": True, "comparison_sha256": digest.hexdigest(),
              "scope": "Original construction, entry/process and sound-manager setter state/effects, all volume-step suffixes in six languages, PC raster and Win32 confirm/cancel/reentry; session settings only, playback, original fades and save persistence pending"}
    report_path.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({k: report[k] for k in ("status", "entry_cases", "process_cases", "volume_setter_cases", "boundary_effects_compared", "render_cases", "render_quads_compared", "composite_pixels_compared")}, indent=2))


if __name__ == "__main__": main()
