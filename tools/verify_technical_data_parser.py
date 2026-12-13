"""Differentially verify the original arena TEC collision-prefix parser."""
import hashlib
import json
import os
from pathlib import Path
import random
import struct
import subprocess

from dol import Dol
from ppc_harness import ROOT, PowerPCMachine, load_default_tools

NAME = "func_8000FC94"
ADDRESS = 0x8000FC94
SOURCE = ROOT / "research/technical_data_parser_candidates.cpp"
LINKER_SCRIPT = ROOT / "research/engine.ld"
DOL_PATH = ROOT / "baserom.dol"
REPORT = ROOT / "build/research/technical-data-parser-verification.json"
PRIMARY_ROOT = ROOT.parent.parent / "wotwdecomp"
ASSET_ROOT = PRIMARY_ROOT / "game/assets/files/GFX"
SOURCE_BASE = 0x81700000
SOURCE_GUARD = 0x100
GAME_BASE = 0x81300000
GAME_GUARD = 0x100
GAME_SIZE = 0x1000
SOURCE_PREFIX_GUARD = bytes((0xD3,)) * SOURCE_GUARD
SOURCE_SUFFIX_GUARD = bytes((0x6B,)) * SOURCE_GUARD
GAME_PREFIX_GUARD = bytes((0xA7,)) * GAME_GUARD
GAME_SUFFIX_GUARD = bytes((0x4C,)) * GAME_GUARD


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def build_candidate():
    zig, linker = load_default_tools()
    out = ROOT / "build/research"
    out.mkdir(parents=True, exist_ok=True)
    obj = out / "technical_data_parser_candidates.o"
    elf = out / "technical_data_parser_candidates.elf"
    env = os.environ.copy()
    for key, name in (("ZIG_GLOBAL_CACHE_DIR", "tec-parser-zig-global"),
                      ("ZIG_LOCAL_CACHE_DIR", "tec-parser-zig-local")):
        cache = ROOT / "build" / name
        cache.mkdir(parents=True, exist_ok=True)
        env[key] = str(cache)
    compile_cmd = [str(zig), "c++", "-target", "powerpc-freestanding-none", "-O2",
                   "-ffreestanding", "-fno-exceptions", "-fno-rtti",
                   "-fno-stack-protector", "-ffp-contract=off", "-fno-vectorize",
                   "-fno-slp-vectorize", "-fno-pic", "-ffunction-sections",
                   "-nostdlib", "-I", str(ROOT), "-I", str(ROOT / "include"),
                   "-c", str(SOURCE), "-o", str(obj)]
    link_cmd = [str(linker), "-m", "elf32ppc", "-T", str(LINKER_SCRIPT),
                "--gc-sections", "-u", NAME,
                "--defsym=func_800099D8=0x800099D8", str(obj), "-o", str(elf)]
    subprocess.run(compile_cmd, cwd=ROOT, env=env, check=True)
    subprocess.run(link_cmd, cwd=ROOT, env=env, check=True)
    versions = {
        "zig": subprocess.check_output([str(zig), "version"], text=True).strip(),
        "linker": subprocess.check_output([str(linker), "--version"], text=True).splitlines()[0],
    }
    return obj, elf, compile_cmd, link_cmd, versions


def read_u32_le(data, offset):
    return struct.unpack_from("<I", data, offset)[0]


def describe_prefix(data):
    if len(data) < 8:
        raise ValueError("TEC fixture is too short for collision-prefix header")
    static_count = read_u32_le(data, 0)
    cursor = 4 + static_count * 0x44
    if cursor + 4 > len(data):
        raise ValueError("Static collision list exceeds TEC fixture")
    group_count = read_u32_le(data, cursor)
    cursor += 4
    groups = []
    for _ in range(group_count):
        if cursor + 28 > len(data):
            raise ValueError("Grouped collision header exceeds TEC fixture")
        vectors = struct.unpack_from("<6f", data, cursor)
        triangle_count = read_u32_le(data, cursor + 24)
        triangle_start = cursor + 28
        cursor = triangle_start + triangle_count * 0x44
        if cursor > len(data):
            raise ValueError("Grouped collision list exceeds TEC fixture")
        groups.append({"vectors": vectors, "count": triangle_count,
                       "triangle_offset": triangle_start})
    return {"static_count": static_count, "group_count": group_count,
            "groups": groups, "prefix_bytes": cursor}


def triangle_record(rng, serial):
    floats = [rng.uniform(-500.0, 500.0) for _ in range(16)]
    # Stable, non-random values at the plane and vertex positions make reports
    # easy to reproduce while still covering signed and fractional values.
    floats[:4] = [float(serial), 1.0, -2.0, 0.25]
    return struct.pack("<16f4B", *floats, serial & 255, 0xA5, 0x5A, 0xC3)


def synthetic_fixture(static_count, group_counts, seed):
    rng = random.Random(seed)
    pieces = [struct.pack("<I", static_count)]
    serial = seed
    for _ in range(static_count):
        pieces.append(triangle_record(rng, serial))
        serial += 1
    pieces.append(struct.pack("<I", len(group_counts)))
    for index, triangle_count in enumerate(group_counts):
        vectors = tuple(rng.uniform(-80.0, 80.0) for _ in range(6))
        pieces.append(struct.pack("<6fI", *vectors, triangle_count))
        for _ in range(triangle_count):
            pieces.append(triangle_record(rng, serial))
            serial += 1
    # The unparsed tail confirms the routine returns at the collision prefix
    # and leaves later technical-data sections untouched.
    pieces.append(b"tail-marker:" + bytes((seed & 255,)) * 23)
    return b"".join(pieces)


def prepare(machine, data):
    source_start = SOURCE_BASE - SOURCE_GUARD
    game_start = GAME_BASE - GAME_GUARD
    machine.cpu.mem_write(source_start, SOURCE_PREFIX_GUARD)
    machine.cpu.mem_write(SOURCE_BASE, data)
    machine.cpu.mem_write(SOURCE_BASE + len(data), SOURCE_SUFFIX_GUARD)
    machine.cpu.mem_write(game_start, GAME_PREFIX_GUARD)
    machine.cpu.mem_write(GAME_BASE, bytes(GAME_SIZE))
    machine.cpu.mem_write(GAME_BASE + GAME_SIZE, GAME_SUFFIX_GUARD)
    machine.cpu.mem_write(0x801A5B44, struct.pack(">I", GAME_BASE))


def verify_semantics(machine, data, layout, returned):
    game = machine.cpu
    static_count = layout["static_count"]
    group_count = layout["group_count"]
    parsed_end = SOURCE_BASE + layout["prefix_bytes"]
    assert returned == parsed_end, (hex(returned), hex(parsed_end))
    assert bytes(game.mem_read(GAME_BASE + 0x2CC, 8)) == struct.pack(
        ">II", static_count, SOURCE_BASE + 4)
    assert bytes(game.mem_read(GAME_BASE + 0x2D4, 4)) == struct.pack(">I", group_count)
    for index, group in enumerate(layout["groups"]):
        triangle_count = group["count"]
        triangle_ptr = SOURCE_BASE + group["triangle_offset"]
        assert bytes(game.mem_read(GAME_BASE + 0x440 + index * 8, 8)) == struct.pack(
            ">II", triangle_count, triangle_ptr)
        vec1 = struct.pack(">3f", *group["vectors"][:3])
        vec2 = struct.pack(">3f", *group["vectors"][3:])
        assert bytes(game.mem_read(GAME_BASE + 0x2D8 + index * 12, 12)) == vec1
        assert bytes(game.mem_read(GAME_BASE + 0x38C + index * 12, 12)) == vec2
    assert bytes(game.mem_read(SOURCE_BASE - SOURCE_GUARD, SOURCE_GUARD)) == SOURCE_PREFIX_GUARD
    assert bytes(game.mem_read(SOURCE_BASE + len(data), len(SOURCE_SUFFIX_GUARD))) == SOURCE_SUFFIX_GUARD
    assert bytes(game.mem_read(GAME_BASE - GAME_GUARD, GAME_GUARD)) == GAME_PREFIX_GUARD
    assert bytes(game.mem_read(GAME_BASE + GAME_SIZE, len(GAME_SUFFIX_GUARD))) == GAME_SUFFIX_GUARD


def run_case(original, candidate, label, data):
    layout = describe_prefix(data)
    prepare(original, data)
    prepare(candidate, data)
    original_return = original.call(NAME, SOURCE_BASE, instruction_budget=1_000_000)
    candidate_return = candidate.call(NAME, SOURCE_BASE, instruction_budget=1_000_000)
    if original_return != candidate_return:
        raise AssertionError(f"{label}: returned boundary differs: {original_return:#x} != {candidate_return:#x}")
    verify_semantics(original, data, layout, original_return)
    verify_semantics(candidate, data, layout, candidate_return)
    ranges = (
        (SOURCE_BASE - SOURCE_GUARD, SOURCE_GUARD + len(data) + len(SOURCE_SUFFIX_GUARD)),
        (GAME_BASE - GAME_GUARD, GAME_GUARD + GAME_SIZE + GAME_GUARD),
    )
    for address, size in ranges:
        expected = bytes(original.cpu.mem_read(address, size))
        actual = bytes(candidate.cpu.mem_read(address, size))
        if expected != actual:
            difference = next(i for i, (a, b) in enumerate(zip(expected, actual)) if a != b)
            raise AssertionError(f"{label}: memory differs at {address + difference:#x}")
    return {"label": label, "input_bytes": len(data),
            "prefix_bytes": layout["prefix_bytes"],
            "static_triangles": layout["static_count"],
            "groups": layout["group_count"],
            "group_triangles": [group["count"] for group in layout["groups"]],
            "returned_end": f"0x{original_return:08X}",
            "input_global_and_guard_bytes_compared": sum(size for _, size in ranges)}


def main():
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text(json.dumps({"status": "not_verified"}, indent=2) + "\n")
    assets = sorted(p for p in ASSET_ROOT.rglob("*") if p.is_file() and p.suffix.lower() == ".tec")
    if not assets:
        raise FileNotFoundError(f"No original TEC fixtures in read-only primary asset tree: {ASSET_ROOT}")
    obj, elf, compile_cmd, link_cmd, versions = build_candidate()
    dol = Dol(DOL_PATH)
    functions = {NAME: (ADDRESS, "gpr")}
    original = PowerPCMachine(dol, functions)
    candidate = PowerPCMachine(dol, functions, elf=elf)

    cases = []
    asset_hashes = {}
    triangle_total = 0
    for path in assets:
        data = path.read_bytes()
        relative = str(Path("../../wotwdecomp") / path.relative_to(PRIMARY_ROOT)).replace("\\", "/")
        asset_hashes[relative] = sha256(path)
        result = run_case(original, candidate, relative, data)
        triangle_total += result["static_triangles"] + sum(result["group_triangles"])
        cases.append(result)

    for index, (static_count, group_counts) in enumerate((
            (0, []), (1, []), (4, []), (0, [0]), (0, [1]), (1, [0, 2]),
            (3, [0, 1, 2]), (2, [3, 0, 1, 2]))):
        data = synthetic_fixture(static_count, group_counts, 0x54454300 + index)
        result = run_case(original, candidate, f"synthetic-{index}", data)
        triangle_total += result["static_triangles"] + sum(result["group_triangles"])
        cases.append(result)

    report = {
        "status": "passed",
        "dol_sha1": dol.sha1,
        "source_sha256": {
            "baserom.dol": sha256(DOL_PATH),
            "research/technical_data_parser_candidates.cpp": sha256(SOURCE),
            "research/engine.ld": sha256(LINKER_SCRIPT),
            "tools/verify_technical_data_parser.py": sha256(Path(__file__)),
            **asset_hashes,
        },
        "asset_provenance": str(PRIMARY_ROOT),
        "asset_files_read_only": True,
        "object_path": str(obj.relative_to(ROOT)).replace("\\", "/"),
        "object_sha256": sha256(obj),
        "elf_path": str(elf.relative_to(ROOT)).replace("\\", "/"),
        "elf_sha256": sha256(elf),
        "per_function": {NAME: len(cases)},
        "per_function_addresses": {NAME: ADDRESS},
        "cases": cases,
        "case_count": len(cases),
        "collision_records_checked": triangle_total,
        "dependency_doubles": {},
        "dependencies": [
            {"name": "func_800C7214", "behavior": "original DOL word-byte-swap helper executed on both sides"},
            {"name": "func_800099D8", "behavior": "original DOL collision-record converter executed on both sides"},
        ],
        "compile_command": compile_cmd,
        "link_command": link_cmd,
        "tool_versions": versions,
        "scope": "Original-vs-C execution over every primary-repository .TEC arena fixture and eight deterministic synthetic layouts. Compares return boundary, all input bytes, the full published game-global block, guard regions, list counts/pointers, vectors, and group records. The parser processes the collision prefix; later technical-data sections remain outside this routine.",
    }
    REPORT.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({"status": report["status"], "case_count": len(cases),
                      "collision_records_checked": triangle_total,
                      "report": str(REPORT)}, indent=2))


if __name__ == "__main__":
    main()
