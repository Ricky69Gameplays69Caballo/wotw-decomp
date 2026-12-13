"""Verify native localization and frontend label text against original CPU execution."""
import argparse
import hashlib
import json
import math
import random
import struct
import tempfile
from pathlib import Path

from native_pc import validate_native_build
from ppc_harness import ROOT, begin_report
from trace_fonts import LABELS, float_bits
from trace_frontend import FrontendTrace, TABLE, frontend_bytes, label_bytes
from trace_gmf import trace_reader
from verify_fonts import f32
from verify_textures import read_png, run


def animation_bytes(advance=True, direction=1, ticks=0, alpha=127, delta=255, alternate=False):
    return struct.pack(">IIBBBB", int(advance), float_bits(direction), ticks, alpha, delta, int(alternate))


def raster(quads, atlases, background):
    scene = bytearray(640 * 480 * 4)
    for y in range(480):
        for x in range(640):
            source, destination = ((y * 512 // 480) * 512 + x * 512 // 640) * 4, (y * 640 + x) * 4
            scene[destination:destination + 4] = background[source:source + 4]
            scene[destination + 3] = 255
    for quad in quads:
        xy = struct.unpack(">4f", struct.pack(">4I", *quad["xy_bits"]))
        x0, y0, x1, y1 = [f32(v * (640 if i % 2 == 0 else 480)) for i, v in enumerate(xy)]
        sx0, sy0, sx1, sy1 = quad["rect"]
        width, pixels = atlases[quad["shader"]]
        color = [255 if (v & 255) > 126 else (v & 255) * 2 for v in quad["color"]]
        for y in range(max(0, math.ceil(y0)), min(480, math.ceil(y1))):
            sy = min(sy1 - 1, sy0 + int(f32(f32(f32(y - y0) / f32(y1 - y0)) * (sy1 - sy0))))
            for x in range(max(0, math.ceil(x0)), min(640, math.ceil(x1))):
                sx = min(sx1 - 1, sx0 + int(f32(f32(f32(x - x0) / f32(x1 - x0)) * (sx1 - sx0))))
                src, dst = (sy * width + sx) * 4, (y * 640 + x) * 4
                alpha = (pixels[src + 3] * color[3] + 127) // 255
                for c in range(3):
                    value = (pixels[src + c] * color[c] + 127) // 255
                    scene[dst + c] = (value * alpha + scene[dst + c] * (255 - alpha) + 127) // 255
    return bytes(scene)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--native-exe", type=Path, required=True)
    args = parser.parse_args()
    report_path = ROOT / "build/pc/frontend-verification.json"
    begin_report(report_path)
    native, _, executable_sha256 = validate_native_build(args.native_exe)
    trace = FrontendTrace()
    asset_root = ROOT / "game/assets/files"
    extracted = asset_root / "GFX/FE/frontend_text.bin"
    extracted.write_bytes(frontend_bytes(trace))
    expected_info = {"languages": 6, "strings": 274, "record_bytes": 255,
                     "scale_step_bits": struct.unpack(">I", trace.dol.read(0x800f1330, 4))[0],
                     "scale_max_bits": struct.unpack(">I", trace.dol.read(0x800f1334, 4))[0],
                     "scale_min_bits": struct.unpack(">I", trace.dol.read(0x800f134c, 4))[0],
                     "override_color": list(struct.unpack(">4I", trace.dol.read(0x800f1310, 16))),
                     "mode_records": [{key: s[key] for key in ("id", "flags", "xy_bits", "height_bits", "scale_bits")}
                                      for s in trace.mode_records()],
                     "decoration_bits": list(struct.unpack(">8I", trace.dol.read(0x800f1348, 32))),
                     "initial_animation_hex": animation_bytes().hex(),
                     "highlight_dimensions": [[128, 32], [128, 32]],
                     "footer_specs": [label_bytes(s).hex() for s in trace.footer_records()]}
    if json.loads(run(native, "--frontend-info", asset_root)) != expected_info:
        raise AssertionError("Native frontend constants or original mode initialization records differ")
    string_cases = 0
    for language in range(256):
        state = trace.change_language(language)
        if state != {"current": language, "valid": language < 6, "save": language}:
            raise AssertionError("Original language setters/getters do not match the recovered state")
        for index in range(274) if language < 6 else (0, 36, 273):
            pointer, text = trace.string(index)
            expected = {"offset": pointer - TABLE, "text_hex": text.hex()}
            if json.loads(run(native, "--get-game-text", asset_root, language, index)) != expected:
                raise AssertionError(f"Game text differs for language {language}, ID {index}")
            string_cases += 1
    trace.machine.call("text_english", 255)
    if trace.machine.call("text_language") != 0 or bytes(trace.cpu.mem_read(0x801a5c04, 1)) != b"\0":
        raise AssertionError("Original English setter did not reset both language bytes")
    rng = random.Random(0xFEC0)
    cases = []
    unsafe_selected_records = []
    for language in range(6):
        for spec in trace.mode_records():
            for selected in (False, True):
                for scale in (1, f32(1.14), f32(1.15)):
                    cases.append((language, {**spec, "selected": selected, "scale_bits": float_bits(scale)}))
        for index in range(274):
            # The original selected multiline width routine strcpy's into a
            # 128-byte stack buffer. Exercise long records unselected;
            # assigning selection to them corrupts saved registers in the DOL.
            text = trace.dol.read(TABLE + (language * 274 + index) * 255, 255).split(b"\0", 1)[0]
            unsafe_selected = b"\n" in text and len(text) >= 128
            if unsafe_selected:
                unsafe_selected_records.append([language, index])
            spec = {**trace.defaults(), "id": index, "xy_bits": [float_bits(.5), float_bits(.25)], "flags": 1,
                    "selected": bool(index & 1) and not unsafe_selected, "alternate": bool(index & 2)}
            cases.append((language, spec))
    for i in range(160):
        spec = {**trace.defaults(), "id": rng.choice([6, 20, 29, 65, 74, 75, 77, 93, 220]),
                "suffix": rng.choice([36, 21, 22]), "selected": bool(i & 1), "animated": bool(i & 2),
                "visible": bool(i % 7), "override_color": bool(i & 4), "alternate": bool(i & 8),
                "flags": rng.choice([0, 1, 2, 3, 4, 7, 65535]),
                "xy_bits": [float_bits(rng.uniform(-1, 1)), float_bits(rng.uniform(-1, 1))],
                "height_bits": float_bits(rng.uniform(.01, .1)), "scale_bits": float_bits(rng.uniform(.9, 1.2)),
                "color": [rng.randrange(256) for _ in range(4)]}
        cases.append((i % 6, spec))
    quads = 0
    for number, (language, spec) in enumerate(cases):
        try:
            expected = trace.label(spec, language)
        except Exception as error:
            (report_path.parent / "frontend-failure.json").write_text(json.dumps({"case": number, "language": language,
                "spec": spec, "original_error": str(error)}, indent=2) + "\n")
            raise
        actual = json.loads(run(native, "--layout-label", asset_root, language, label_bytes(spec).hex()))
        if actual != expected:
            (report_path.parent / "frontend-failure.json").write_text(json.dumps({"case": number, "language": language,
                "spec": spec, "expected": expected, "actual": actual}, indent=2) + "\n")
            raise AssertionError(f"Label case {number} differs; see frontend-failure.json")
        quads += len(actual["quads"])
    # Stateful scale transitions across render calls, including reversal and clamping.
    spec = {**trace.mode_records()[0], "scale_bits": float_bits(1)}
    for selected in [True] * 12 + [False] * 12:
        spec["selected"] = selected
        expected = trace.label(spec)
        actual = json.loads(run(native, "--layout-label", asset_root, 0, label_bytes(spec).hex()))
        if actual != expected:
            raise AssertionError("Sequential label animation differs")
        spec["scale_bits"] = actual["scale_bits"]
        quads += len(actual["quads"])
    render_cases = []
    for language in range(6):
        for i, base in enumerate(trace.mode_records() + trace.footer_records()):
            for selected in (False, True):
                for alternate in (False, True):
                    spec = {**base, "selected": selected, "pulse": bool(i & 1), "alternate": bool(i & 2)}
                    phase = animation_bytes(advance=bool(i % 3), direction=-1 if alternate else 1,
                                            ticks=1 if alternate else 14, alternate=alternate)
                    render_cases.append((language, spec, phase))
        for index in range(274):
            text = trace.dol.read(TABLE + (language * 274 + index) * 255, 255).split(b"\0", 1)[0]
            if b"\n" in text and len(text) < 128 and all(c < 128 for c in text):
                spec = {**trace.defaults(), "id": index, "selected": True, "alternate": bool(index & 1),
                        "flags": index % 8, "pulse": bool(index & 2)}
                render_cases.append((language, spec, animation_bytes(alternate=bool(index & 1))))
    for alpha in range(256):
        for delta in (2, 254):
            spec = {**trace.mode_records()[0], "visible": True, "selected": bool(alpha & 1),
                    "animated": bool(alpha & 2), "pulse": True, "override_color": bool(alpha & 4)}
            phase = animation_bytes(advance=bool(alpha % 7), direction=-1 if alpha & 8 else 1,
                                    ticks=(0, 1, 14, 15, 25, 255)[alpha % 6], alpha=alpha, delta=delta, alternate=bool(alpha & 16))
            render_cases.append((alpha % 6, spec, phase))
    render_quads, panels = 0, 0
    for number, (language, spec, phase) in enumerate(render_cases):
        expected = trace.render_label(spec, language, phase)
        actual = json.loads(run(native, "--render-label", asset_root, language, label_bytes(spec).hex(), phase.hex()))
        if actual != expected:
            (report_path.parent / "decoration-failure.json").write_text(json.dumps({"case": number, "language": language,
                "spec": spec, "phase": phase.hex(), "expected": expected, "actual": actual}, indent=2) + "\n")
            raise AssertionError(f"Full label case {number} differs; see decoration-failure.json")
        render_quads += len(actual["quads"])
        panels += sum(q["shader"] >= 8 for q in actual["quads"])
    spec = {**trace.mode_records()[0], "pulse": True}
    phase = animation_bytes()
    for i in range(120):
        spec.update(selected=bool(i % 30 < 24), visible=bool(i % 17), flags=i % 8)
        phase = bytes.fromhex(expected["animation_hex"]) if i else phase
        phase = struct.pack(">I", int(bool(i % 7))) + phase[4:]
        expected = trace.render_label(spec, i % 6, phase)
        actual = json.loads(run(native, "--render-label", asset_root, i % 6, label_bytes(spec).hex(), phase.hex()))
        if actual != expected:
            raise AssertionError(f"Stateful full label render {i} differs")
        spec["scale_bits"] = actual["scale_bits"]
        render_quads += len(actual["quads"])
        panels += sum(q["shader"] >= 8 for q in actual["quads"])
    rejected = []
    for name, language, index in [("bad_language", "256", "0"), ("negative_language", "-1", "0"),
                                  ("invalid_language", "no", "0"), ("bad_id", "0", "274"), ("negative_id", "0", "-1")]:
        run(native, "--get-game-text", asset_root, language, index, expected_code=41); rejected.append(name)
    good_spec = label_bytes(trace.defaults())
    for name, bad in [("short_label", good_spec[:-1]), ("invalid_label_state", good_spec[:6] + b"\0\x10" + good_spec[8:]),
                      ("invalid_style", good_spec[:3] + b"\x02" + good_spec[4:]),
                      ("nonfinite_scale", good_spec[:20] + bytes.fromhex("7fc00000") + good_spec[24:])]:
        run(native, "--layout-label", asset_root, 0, bad.hex(), expected_code=41); rejected.append(name)
    for name, phase in [("short_phase", animation_bytes()[:-1]),
                        ("invalid_advance", b"\0\0\0\x02" + animation_bytes()[4:]),
                        ("invalid_direction", animation_bytes()[:4] + bytes.fromhex("7fc00000") + animation_bytes()[8:]),
                        ("invalid_panel", animation_bytes()[:-1] + b"\x02")]:
        run(native, "--render-label", asset_root, 0, good_spec.hex(), phase.hex(), expected_code=41); rejected.append(name)
    unsafe = {**trace.defaults(), "selected": True, "id": 243}
    run(native, "--render-label", asset_root, 0, label_bytes(unsafe).hex(), animation_bytes().hex(), expected_code=41)
    rejected.append("original_stack_overflow_configuration")
    signed = next((lang, index) for lang in range(6) for index in range(274)
                  if b"\n" in (t := trace.dol.read(TABLE + (lang * 274 + index) * 255, 255).split(b"\0", 1)[0])
                  and len(t) < 128 and any(c >= 128 for c in t))
    unsafe["id"] = signed[1]
    run(native, "--render-label", asset_root, signed[0], label_bytes(unsafe).hex(), animation_bytes().hex(), expected_code=41)
    rejected.append("original_signed_multiline_lookup_configuration")
    with tempfile.TemporaryDirectory(prefix="wotw-frontend-") as temporary:
        path = Path(temporary) / "GFX/FE/frontend_text.bin"
        path.parent.mkdir(parents=True)
        good = extracted.read_bytes()
        for name, bad in [("truncated_data", good[:-1]), ("trailing_data", good + b"x"), ("bad_magic", b"BAD!" + good[4:]),
                          ("bad_count", good[:8] + bytes(4) + good[12:]),
                          ("bad_animation", good[:20] + bytes(4) + good[24:]),
                          ("bad_mode_id", good[:48] + b"\xff\xff" + good[50:]),
                          ("unterminated_record", good[:320] + b"a" * 255 + good[575:]),
                          ("bad_decoration_constant", good[:188] + bytes.fromhex("7fc00000") + good[192:]),
                          ("bad_phase_threshold", good[:200] + bytes.fromhex("7f7fffff") + good[204:]),
                          ("bad_initial_phase", good[:220] + b"\0\0\0\x02" + good[224:]),
                          ("bad_panel_dimensions", good[:232] + bytes(2) + good[234:]),
                          ("bad_footer_record", good[:240] + b"\xff\xff" + good[242:])]:
            path.write_bytes(bad)
            run(native, "--frontend-info", temporary, expected_code=40); rejected.append(name)
    preview = report_path.parent / "menu-text-preview.png"
    run(native, "--export-menu-text", asset_root, preview)
    w, h, pixels = read_png(preview)
    atlases = []
    mapping = {n["label"]: n["index"] for n in trace_reader(asset_root / "GFX/SFX/FONT.gmf", trace.dol)["texture_names"]}
    for label in LABELS:
        png = report_path.parent / f"frontend-atlas-{label}.png"
        run(native, "--export-texture", asset_root, "GFX\\SFX\\FONT.PS2", mapping[label], png)
        width, _, data = read_png(png); atlases.append((width, data))
    metadata = trace_reader(asset_root / "GFX/FE/FE.gmf", trace.dol)
    mapping = {n["label"]: n["index"] for n in metadata["texture_names"]}
    for label in ("HILI", "HIL2"):
        png = report_path.parent / f"frontend-atlas-{label}.png"
        run(native, "--export-texture", asset_root, "GFX\\FE\\FE.PS2", mapping[label], png)
        width, height, data = read_png(png)
        if (width, height) != (128, 32):
            raise AssertionError("Original loader selection texture dimensions differ")
        atlases.append((width, data))
    run(native, "--export-texture", asset_root, "GFX\\FE\\BG1.PS2", 1, report_path.parent / "BG1.png")
    _, _, background = read_png(report_path.parent / "BG1.png")
    original_quads = trace.mode_frame(reset=True)
    if (w, h) != (640, 480) or pixels != raster(original_quads, atlases, background):
        raise AssertionError("Native mode text preview differs from original label quad reference")
    frame_cases = 1
    frame_records = [{"language": 0, "render_calls": 1, "selection": 0, "alternate_panel": False,
                      "sha256": hashlib.sha256(pixels).hexdigest()}]
    for language, frames in enumerate((1, 15, 16, 40, 41, 80)):
        if not language:
            continue
        selection = language % 4
        for frame in range(frames):
            original_quads = trace.mode_frame(selection, language, reset=frame == 0, alternate=bool(language & 1))
        path = report_path.parent / f"menu-frame-{language}.png"
        run(native, "--export-menu-frame", asset_root, language, frames, selection | ((language & 1) << 2), path)
        width, height, rgba = read_png(path)
        if (width, height) != (640, 480) or rgba != raster(original_quads, atlases, background):
            raise AssertionError(f"Menu frame differs for language {language}, frame {frames}")
        frame_cases += 1
        frame_records.append({"language": language, "render_calls": frames, "selection": selection,
                              "alternate_panel": bool(language & 1), "sha256": hashlib.sha256(rgba).hexdigest()})
    capture = report_path.parent / "menu-text-window.png"
    run(native, "--menu-text-test", asset_root, capture)
    w, h, captured = read_png(capture)
    if (w, h) != (760, 620) or captured[(288 * w + 380) * 4:(288 * w + 380) * 4 + 4] != pixels[(240 * 640 + 320) * 4:(240 * 640 + 320) * 4 + 4]:
        raise AssertionError("Menu text window did not paint the expected center pixel")
    sources = ["tools/verify_frontend.py", "tools/trace_frontend.py", "tools/trace_fonts.py", "tools/trace_gmf.py",
               "tools/verify_fonts.py", "tools/verify_textures.py", "tools/analyze_startup.py", "tools/native_pc.py", "tools/ppc_harness.py", "tools/dol.py"]
    report = {"status": "passed", "dol_sha1": trace.dol.sha1, "executable_sha256": executable_sha256,
              "source_sha256": {p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest() for p in sources},
              "data": {"path": extracted.relative_to(asset_root).as_posix(), "sha256": hashlib.sha256(extracted.read_bytes()).hexdigest()},
              "languages": 6, "string_records": 1644, "string_lookup_cases": string_cases,
              "label_cases": len(cases) + 24, "label_quads_compared": quads, "mode_records": 7,
              "render_cases": len(render_cases) + 120, "render_quads_compared": render_quads, "panels_compared": panels,
              "footer_records": 2, "frame_cases": frame_cases,
              "frames": frame_records,
              "original_initial_control_offsets": trace.mode_chain,
              "original_unsafe_selected_multiline_records": unsafe_selected_records,
              "scene_pixels_compared": frame_cases * 640 * 480, "scene_sha256": hashlib.sha256(pixels).hexdigest(),
              "inputs_rejected": rejected, "window_verified": True,
              "scope": "Localization, label text, selection panels, scale/panel/alpha animation and footer; frame exports preserve constructor state; window checks recovered mode entry and direction-input integration; selected multiline panels restricted to ASCII under 128 bytes; mode logic verified separately, destination screens and general persistent font state remain unported"}
    report_path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({key: report[key] for key in ("status", "string_records", "string_lookup_cases", "label_cases", "render_cases", "render_quads_compared", "panels_compared", "scene_pixels_compared")}, indent=2))
    print(report_path)


if __name__ == "__main__":
    main()
