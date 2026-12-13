"""Audit the original kitchen TEC collision prefix; this does not run physics."""
import hashlib
import json
import math
import struct
from dol import Dol
from ppc_harness import ROOT, PowerPCMachine, begin_report


def main():
    output = ROOT / "build/research/kitchen-collision-prefix.json"
    begin_report(output)
    path = ROOT / "game/assets/files/GFX/KITCHEN/kitchen.TEC"
    data = path.read_bytes()
    if len(data) != 24200 or struct.unpack_from("<I", data)[0] != 116:
        raise ValueError("Expected the original NTSC-U kitchen technical data")
    dol = Dol(ROOT / "baserom.dol")
    machine = PowerPCMachine(dol, {"prefix": (0x8000fc94, "gpr")})
    cpu = machine.cpu
    source, global_object = 0x81400000, 0x81300000
    cpu.mem_write(source, data)
    cpu.mem_write(0x801a5b44, struct.pack(">I", global_object))
    end = machine.call("prefix", source, instruction_budget=500000)

    def triangle(offset):
        raw = data[offset:offset+68]
        values = struct.unpack("<16f4B", raw)
        if not all(math.isfinite(v) for v in values[:16]):
            raise ValueError("Nonfinite source collision triangle")
        # The original byte-swap routines cover the sixteen float words and
        # preserve the four trailing bytes. No field meaning is guessed here.
        expected = b"".join(raw[i:i+4][::-1] for i in range(0, 64, 4)) + raw[64:]
        if bytes(cpu.mem_read(source+offset, 68)) != expected:
            raise AssertionError("Original converted collision record differs")
        return values

    count, pointer = struct.unpack(">2I", cpu.mem_read(global_object+0x2cc, 8))
    if (count, pointer) != (116, source+4):
        raise AssertionError("Original static collision list differs")
    static = [triangle(4+i*68) for i in range(count)]
    offset = 4+count*68
    groups = struct.unpack_from("<I", data, offset)[0]
    if groups != 6 or struct.unpack(">I", cpu.mem_read(global_object+0x2d4, 4))[0] != groups:
        raise AssertionError("Original grouped collision list count differs")
    offset += 4
    grouped = []
    for index in range(groups):
        values = struct.unpack_from("<6fI", data, offset)
        triangles = values[6]
        first = offset+28
        original = struct.unpack(">2I", cpu.mem_read(global_object+0x440+index*8, 8))
        if original != (triangles, source+first):
            raise AssertionError("Original group record count/pointer differs")
        for field, address in ((values[:3], global_object+0x2d8+index*12),
                               (values[3:6], global_object+0x38c+index*12)):
            if struct.unpack(">3f", cpu.mem_read(address, 12)) != field:
                raise AssertionError("Original group vectors differ")
        for n in range(triangles):
            triangle(first+n*68)
        grouped.append({"index": index, "source_offset": offset, "vectors": values[:6], "triangles": triangles})
        offset = first+triangles*68
    if offset != 13776 or source+offset != end:
        raise AssertionError("Original collision parser returned a different prefix boundary")
    floors = [i for i, t in enumerate(static) if t[:4] == (0, 1, 0, 0)]
    if floors != [22, 23]:
        raise AssertionError("Original floor plane records differ")
    vertices = [t[4:13] for t in static]
    bounds = [[min(v[k] for v in vertices for k in range(axis, 9, 3)),
               max(v[k] for v in vertices for k in range(axis, 9, 3))] for axis in range(3)]
    report = {"status": "passed", "dol_sha1": dol.sha1,
              "source": str(path.relative_to(ROOT)), "source_sha256": hashlib.sha256(data).hexdigest(),
              "verifier_sha256": hashlib.sha256((ROOT/"tools/trace_kitchen_collision.py").read_bytes()).hexdigest(),
              "original_parser": "0x8000FC94", "triangle_byte_swap": "0x800099D8",
              "source_bytes": len(data), "prefix_bytes": offset, "remaining_bytes": len(data)-offset,
              "static_triangles": count, "grouped_lists": grouped,
              "triangles_compared": count+sum(g["triangles"] for g in grouped),
              "floor_records": floors, "static_bounds": bounds,
              "scope": "Original technical-data collision-prefix parser executed completely, with every static/grouped triangle checked after endian conversion. Remaining technical-data sections, collision response, player spheres, transforms and gameplay were not executed. The native movement preview still uses its rendered-floor guard."}
    output.write_text(json.dumps(report, indent=2)+"\n", encoding="utf-8")
    print(f"Original kitchen collision prefix passed: {report['triangles_compared']} triangles, 6 groups, {offset}/{len(data)} bytes; physics not implemented.")


if __name__ == "__main__":
    main()
