"""Compare native font metadata, draw requests and widths with the original game."""
import argparse
import hashlib
import json
import math
import random
import shutil
import struct
import tempfile
from pathlib import Path

from native_pc import validate_native_build
from ppc_harness import ROOT, begin_report
from trace_fonts import LABELS, FontTrace, metrics_bytes
from trace_gmf import trace_reader
from verify_textures import read_png, run


def f32(value):
    return struct.unpack(">f", struct.pack(">f", value))[0]


def reference_scene(trace, atlas_pixels, background):
    """New PC raster policy, fed by original game quads, not native layout output."""
    pixels = bytearray(640 * 480 * 4)
    for y in range(480):
        for x in range(640):
            source = ((y * 512 // 480) * 512 + x * 512 // 640) * 4
            p = (y * 640 + x) * 4
            pixels[p:p + 4] = background[source:source + 4]
            pixels[p + 3] = 255
    lines = [(b"Tom and Jerry", .09, .075, False, 1), (b"War of the Whiskers", .23, .055, False, 1),
             (b"Recovered text\nalignment", .48, .038, True, 3),
             (b"\x08x  Select   \x08o  Back", .74, .032, True, 1),
             (b"Normal  \x071Highlight  \x070Normal", .86, .027, True, 1)]
    for text, y, height, alternate, flags in lines:
        for quad in trace.formatted(text, alternate, x=.5, y=f32(y), height=f32(height), flags=flags,
                                    color=trace.info()["default_color"])["quads"]:
            coordinates = struct.unpack(">4f", struct.pack(">4I", *quad["xy_bits"]))
            x0, y0, x1, y1 = [f32(v * (640 if i % 2 == 0 else 480)) for i, v in enumerate(coordinates)]
            sx0, sy0, sx1, sy1 = quad["rect"]
            atlas_width, atlas = atlas_pixels[quad["shader"]]
            modulation = [255 if (v & 255) > 126 else (v & 255) * 2 for v in quad["color"]]
            for dy in range(max(0, math.ceil(y0)), min(480, math.ceil(y1))):
                sy = min(sy1 - 1, sy0 + int(f32(f32(f32(dy - y0) / f32(y1 - y0)) * (sy1 - sy0))))
                for dx in range(max(0, math.ceil(x0)), min(640, math.ceil(x1))):
                    sx = min(sx1 - 1, sx0 + int(f32(f32(f32(dx - x0) / f32(x1 - x0)) * (sx1 - sx0))))
                    source, p = (sy * atlas_width + sx) * 4, (dy * 640 + dx) * 4
                    alpha = (atlas[source + 3] * modulation[3] + 127) // 255
                    for c in range(3):
                        value = (atlas[source + c] * modulation[c] + 127) // 255
                        pixels[p + c] = (value * alpha + pixels[p + c] * (255 - alpha) + 127) // 255
    return bytes(pixels)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--native-exe", type=Path, required=True)
    args = parser.parse_args()
    output = ROOT / "build/pc/font-verification.json"
    begin_report(output)
    native, _, executable_sha256 = validate_native_build(args.native_exe)
    trace = FontTrace()
    asset_root = ROOT / "game/assets/files"
    atlas_trace = trace_reader(asset_root / "GFX/SFX/FONT.gmf", trace.dol)
    atlas_indices = {item["label"]: item["index"] for item in atlas_trace["texture_names"]}
    for icon in trace.info()["icons"]:
        texture = atlas_trace["textures"][atlas_indices[LABELS[icon["shader"]]]]
        if (texture["width"], texture["height"]) != (icon["width"], icon["height"]):
            raise AssertionError("Controlled font trace dimensions differ from the original asset loader")
    metrics = asset_root / "GFX/SFX/font_metrics.bin"
    metrics.write_bytes(metrics_bytes(trace))
    actual = json.loads(run(native, "--font-info", asset_root))
    original_info = trace.info()
    expected = {key: value for key, value in original_info.items() if key != "shader_lookups"}
    if actual != expected:
        raise AssertionError("Native glyph records, lookup tables or defaults differ from original initialization")
    rng = random.Random(0xF017)
    cases = [(bytes([byte]), alternate, 0, 0, 30, None) for alternate in (False, True)
             for byte in range(1, 256) if byte not in (7, 8, 11)]
    special = [b"", b"Tom and Jerry", b"War of the Whiskers", b"aA zZ", b"'\x92'", b"\xe4iii\xe9zz",
               b"\xe0\nTom", b"Tom\tJerry", b"\tA", b"\n\nA", b"\x0bA B", b"\x0b\xe9ii",
               b"A\x0b\nB", b"1234567890 !?", b"\x01 \x02\x03", bytes([255, 241, 196, 228]), b"i" * 200]
    for alternate in (False, True):
        for text in special:
            for height in (1.25, 17, 30, 41.375, 128):
                cases.append((text, alternate, f32(-0.135), f32(0.075), height, None))
    allowed = [v for v in range(1, 256) if v not in (7, 8, 11)]
    for i in range(300):
        cases.append((bytes(rng.choices(allowed, k=rng.randrange(1, 48))), bool(i & 1),
                      f32(rng.uniform(-2, 2)), f32(rng.uniform(-2, 2)), f32(rng.uniform(1, 100)), None))
    control_strings = [b"\x08" + bytes([c]) + b" A\xe9" for c in b"xXoOtTsSiIdD"]
    control_strings += [b"\x08x\x08X\x08o\x08i\x08s\x08I A", b"\x08d\n\x08x\tA",
                        b"\x0b\x08X A", b"\x0b\x071 A", b"\x071A\xe9\x070B",
                        b"\x08X\x08x\x08O\x08o\x08I\x08i", b"\x08o\x08T\x08s"]
    colors = [None, [60, 90, 120, 45], [0, 126, 127, 255]]
    for alternate in (False, True):
        for text in control_strings:
            for height in (.03, 1.25, 41.375):
                for color in colors:
                    if b"\x070" in text and color is None:
                        continue
                    cases.append((text, alternate, f32(.213), f32(-.075), f32(height), color))
        for operand in range(1, 256):
            cases.append((b"A\x07" + bytes([operand]) + b"B", alternate, .25, .125, .03125, [90, 10, 127, 50]))
    quad_count = 0
    for number, (text, alternate, x, y, height, color) in enumerate(cases):
        expected = trace.execute(text, alternate, x=x, y=y, height=height, color=color)
        extra = [] if color is None else [bytes(color).hex()]
        actual = json.loads(run(native, "--layout-text", asset_root, int(alternate), format(x, ".9g"),
                                format(y, ".9g"), format(height, ".9g"), text.hex(), *extra))
        if actual != expected:
            (output.parent / "font-failure.json").write_text(json.dumps({"case": number, "text_hex": text.hex(),
                "alternate": alternate, "x": x, "y": y, "height": height, "expected": expected, "actual": actual}, indent=2) + "\n")
            raise AssertionError(f"Native text case {number} differs from original; see build/pc/font-failure.json")
        quad_count += len(actual["quads"])
    formatted_strings = [b"", b"Tom and Jerry", b"Tom\nJerry", b"One\nTwo\nThree", b"1\n2\n3\n4",
                         b"\nA", b"A\n", b"A\n\nB", b"\n\nA\nB\n\n", b"\n\n", b"A\nB\nC\nD\nE",
                         b"\x071Color\x070 reset\nNormal", b"\x08X Accept\n\x08o Back",
                         b"\x08x\n\x08o\n\x08i", b"\xe9\xe4\n\x0bA\tB", b"100% complete"]
    formatted_cases = []
    for alternate in (False, True):
        for text in formatted_strings:
            for flags in range(8):
                for height in (.035, 1.25, 41.375):
                    formatted_cases.append((text, alternate, .5, f32(.375), f32(height), flags, [60, 90, 120, 45]))
    for i in range(120):
        tokens = [rng.choice([b"Tom", b"\xe9\xe4", b"\x08X A", b"\x08o B", b"\x071R\x070N", b"\x0bA"])
                  for _ in range(rng.randrange(1, 8))]
        formatted_cases.append((b"\n".join(tokens), bool(i & 1), f32(rng.uniform(-1, 1)),
                                f32(rng.uniform(-1, 1)), f32(rng.uniform(.01, 3)), rng.choice([0, 1, 2, 3, 4, 7, 65535]),
                                [rng.randrange(256) for _ in range(4)]))
    formatted_quads = 0
    for number, (text, alternate, x, y, height, flags, color) in enumerate(formatted_cases):
        expected = trace.formatted(text, alternate, x=x, y=y, height=height, flags=flags, color=color)
        actual = json.loads(run(native, "--layout-formatted", asset_root, int(alternate), format(x, ".9g"),
                                format(y, ".9g"), format(height, ".9g"), flags, text.hex(), bytes(color).hex()))
        if actual != expected:
            (output.parent / "formatted-font-failure.json").write_text(json.dumps({"case": number, "text_hex": text.hex(),
                "alternate": alternate, "x": x, "y": y, "height": height, "flags": flags, "color": color,
                "expected": expected, "actual": actual}, indent=2) + "\n")
            raise AssertionError(f"Formatted text case {number} differs; see build/pc/formatted-font-failure.json")
        formatted_quads += len(actual["quads"])
    rejected = []
    for name, text, x, height in [("unknown_icon", "0841", "0", "30"), ("reset_without_color", "0730", "0", "30"),
                                  ("incomplete_icon", "08", "0", "30"), ("incomplete_color", "07", "0", "30"),
                                  ("incomplete_half_size", "0b", "0", "30"), ("embedded_nul", "410042", "0", "30"),
                                  ("invalid_hex", "zz", "0", "30"), ("odd_hex", "a", "0", "30"),
                                  ("nonfinite_position", "41", "nan", "30"), ("zero_height", "41", "0", "0"),
                                  ("oversized_height", "41", "0", "513"), ("oversized_text", "41" * 241, "0", "30")]:
        run(native, "--layout-text", asset_root, 0, x, 0, height, text, expected_code=31)
        rejected.append(name)
    for name, flags, text in [("oversized_flags", "65536", "41"), ("negative_flags", "-1", "41"),
                              ("invalid_flags", "bad", "41"), ("control_split_by_newline", "0", "080a78")]:
        run(native, "--layout-formatted", asset_root, 0, 0, 0, 30, flags, text, expected_code=31)
        rejected.append(name)
    with tempfile.TemporaryDirectory(prefix="wotw-font-check-") as folder:
        path = Path(folder) / "GFX/SFX/font_metrics.bin"
        path.parent.mkdir(parents=True)
        good = metrics.read_bytes()
        for name, bad in [("truncated_metrics", good[:-1]), ("trailing_metrics", good + b"x"),
                          ("invalid_metrics_magic", b"BAD!" + good[4:]),
                          ("zero_nominal_height", good[:16] + bytes(4) + good[20:]),
                          ("zero_display_width", good[:1174] + bytes(4) + good[1178:]),
                          ("invalid_icon", good[:1198] + bytes(4) + good[1202:]),
                          ("duplicate_icon_shader", good[:1206] + good[1198:1202] + good[1210:]),
                          ("invalid_glyph_bounds", good[:51] + bytes([0]) + good[52:])]:
            path.write_bytes(bad)
            run(native, "--font-info", folder, expected_code=30)
            rejected.append(name)
        for relative in ("GFX/SFX/FONT.gmf", "GFX/FE/BG1.gmf"):
            destination = Path(folder) / relative
            destination.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(asset_root / relative, destination)
        bad = bytearray(good); struct.pack_into(">H", bad, 1202, 64)
        path.write_bytes(bad)
        run(native, "--font-info", folder) # Structurally valid, but wrong for this atlas.
        run(native, "--export-font-preview", folder, Path(folder) / "bad.png", expected_code=32)
        rejected.append("icon_metrics_exceed_atlas")
    native_png = output.parent / "font-preview.png"
    run(native, "--export-font-preview", asset_root, native_png)
    w, h, native_scene = read_png(native_png)
    if (w, h) != (640, 480):
        raise AssertionError("Native font preview dimensions differ")
    atlas_pixels = []
    for label in LABELS:
        index = atlas_indices[label]
        path = output.parent / f"font-atlas-{label}.png"
        run(native, "--export-texture", asset_root, "GFX\\SFX\\FONT.PS2", index, path)
        width, _, pixels = read_png(path); atlas_pixels.append((width, pixels))
    run(native, "--export-texture", asset_root, "GFX\\FE\\BG1.PS2", 1, output.parent / "BG1.png")
    _, _, background = read_png(output.parent / "BG1.png")
    expected_scene = reference_scene(trace, atlas_pixels, background)
    if native_scene != expected_scene:
        difference = next(i for i, (a, b) in enumerate(zip(native_scene, expected_scene)) if a != b)
        raise AssertionError(f"Native font scene differs from original-quad reference at byte {difference}")
    capture = output.parent / "font-window-preview.png"
    run(native, "--font-preview-test", asset_root, capture)
    w, h, window = read_png(capture)
    if (w, h) != (760, 620) or window[(288 * w + 380) * 4:(288 * w + 380) * 4 + 4] != native_scene[(240 * 640 + 320) * 4:(240 * 640 + 320) * 4 + 4]:
        raise AssertionError("Native font window did not paint the preview's center pixel")
    sources = ["tools/verify_fonts.py", "tools/trace_fonts.py", "tools/trace_gmf.py", "tools/analyze_startup.py", "tools/verify_textures.py", "tools/native_pc.py", "tools/ppc_harness.py", "tools/dol.py"]
    report = {"status": "passed", "dol_sha1": trace.dol.sha1, "executable_sha256": executable_sha256,
              "source_sha256": {p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest() for p in sources},
              "metrics": {"path": str(metrics.relative_to(asset_root).as_posix()), "sha256": hashlib.sha256(metrics.read_bytes()).hexdigest()},
              "glyph_records": 174, "styles": ["FONT", "FONG"], "text_cases": len(cases),
              "quads_compared": quad_count, "widths_compared": len(cases), "scene_pixels_compared": 640 * 480,
              "formatted_text_cases": len(formatted_cases), "formatted_quads_compared": formatted_quads,
              "scene_sha256": hashlib.sha256(native_scene).hexdigest(), "inputs_rejected": rejected,
              "original_initialization": original_info, "window_test": {"passed": True, "capture": str(capture)},
              "atlas_indices": atlas_indices,
              "scope": "Original initialized font draw/width controls and post-printf formatted layout; fresh object per case, original vsprintf/strtok execute; new PC raster policy, original GPU unverified"}
    output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({key: report[key] for key in ("status", "glyph_records", "text_cases", "quads_compared", "formatted_text_cases", "formatted_quads_compared", "scene_pixels_compared")}, indent=2))
    print(output)


if __name__ == "__main__":
    main()
