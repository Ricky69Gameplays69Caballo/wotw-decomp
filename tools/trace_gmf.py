"""Trace the original GDS reader with bounded file/heap callbacks and captured GX setup."""
import argparse
import json
import struct
from pathlib import Path

from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import UC_PPC_REG_3, UC_PPC_REG_LR, UC_PPC_REG_PC
from dol import Dol
from ppc_harness import ROOT, PowerPCMachine
from analyze_startup import symbol_index

OBJECT, READER, HEAP = 0x81200000, 0x81e00000, 0x81400000


def trace_reader(path, dol=None, geometry_dump=None, character=False, instruction_budget=10000000):
    dol = dol or Dol(ROOT / "baserom.dol")
    data = Path(path).read_bytes()
    machine = PowerPCMachine(dol, {"reader": (0x800af188 if character else 0x800b2958, None)})
    cpu = machine.cpu
    names = {name: address for address, name in symbol_index(dol).items()}
    position, heap = 0, HEAP
    reads, allocations, textures, palettes, texture_objects = [], [], [], {}, {}
    texture_wraps = []
    palette_bytes = {}
    cpu.mem_write(READER, bytes.fromhex("4e800020"))
    cpu.mem_write(0x801886a8, struct.pack(">I", 0x81210000))
    # The geometry path uses a second, distinct scratch array for unique
    # primitive groups. Both arrays are initialized by the engine at startup.
    cpu.mem_write(0x801886ac, struct.pack(">I", 0x81220000))
    cpu.mem_write(0x801888ec, struct.pack(">I", 4096))

    def register(i):
        return cpu.reg_read(UC_PPC_REG_3 + i - 3)

    def file_offset(pointer):
        for read in reversed(reads):
            if read["target"] <= pointer < read["target"] + read["size"]:
                return read["offset"] + pointer - read["target"]
        raise ValueError(f"GX data pointer is not in a file read: {pointer:#x}")

    def finish(result=0):
        cpu.reg_write(UC_PPC_REG_3, result)
        cpu.reg_write(UC_PPC_REG_PC, cpu.reg_read(UC_PPC_REG_LR))

    def hook(uc, address, size, user):
        nonlocal position, heap
        if address == READER:
            target, length = register(3), register(4)
            if length > len(data) - position:
                raise ValueError(f"Original reader goes beyond file at {position:#x}+{length:#x}")
            reads.append({"offset": position, "size": length, "target": target})
            cpu.mem_write(target, data[position:position + length])
            position += length
            finish()
        elif address == names["PSR_Malloc"]:
            length, alignment = register(3), register(4)
            if not alignment or alignment & (alignment - 1):
                raise ValueError(f"Unexpected allocator alignment: {alignment}")
            heap = (heap + alignment - 1) & -alignment
            if length > 0x81d00000 - heap:
                raise ValueError("Original reader exceeds bounded research heap")
            pointer = heap
            heap += max(length, 32)
            allocations.append({"size": length, "alignment": alignment, "pointer": pointer})
            finish(pointer)
        elif address == 0x80089d50: # Cache maintenance, not file parsing.
            finish()
        elif address == names["GXInitTlutObj"]:
            if geometry_dump is not None:
                palette_bytes[file_offset(register(4))]=bytes(cpu.mem_read(register(4),register(6)*2))
            palettes[register(3)] = {"palette_offset": file_offset(register(4)),
                                      "palette_format": register(5), "palette_entries": register(6)}
            finish()
        elif address in (names["GXInitTexObj"], names["GXInitTexObjCI"]):
            texture = {"data_offset": file_offset(register(4)), "width": register(5),
                       "height": register(6), "format": register(7), "mipmaps": bool(register(10))}
            if address == names["GXInitTexObjCI"]:
                if not palettes:
                    raise ValueError("Original loader initialized a paletted texture without a palette")
                texture.update(next(reversed(palettes.values())))
            texture_objects[register(3) - 4] = len(textures)
            texture_wraps.append((register(8), register(9)))
            textures.append(texture)
            finish()
        elif address == names["GXInitTexObjLOD"]:
            finish()
        elif address in (names["OSReport"], 0x800b6178, names.get("func_800B9E08")):
            raise ValueError(f"Original reader reached an error/report path at {address:#x}")

    cpu.hook_add(UC_HOOK_CODE, hook)
    machine.call("reader", OBJECT, READER, 0, 0, instruction_budget=instruction_budget)
    if position != len(data):
        raise ValueError(f"Original reader consumed {position} of {len(data)} bytes")
    # Follow the original reader's relocated shader references, rather than
    # assuming name order equals GX texture creation order.
    name_count, name_pointer = struct.unpack(">2I", cpu.mem_read(OBJECT + 12, 8))
    slot_count = struct.unpack(">I", cpu.mem_read(OBJECT + 4, 4))[0]
    references = struct.unpack(">I", cpu.mem_read(OBJECT + 32, 4))[0]
    if name_count > 4096 or slot_count > 4096:
        raise ValueError("Original name/reference table exceeds the research bound")
    texture_names = []
    for i in range(name_count):
        record = bytes(cpu.mem_read(name_pointer + i * 8, 8))
        label, slot = record[:4].decode("ascii"), struct.unpack_from(">I", record, 4)[0]
        if slot >= slot_count:
            raise ValueError(f"Original name {label} references an invalid slot")
        descriptor = struct.unpack(">I", cpu.mem_read(references + slot * 12, 4))[0]
        if descriptor not in texture_objects:
            raise ValueError(f"Original name {label} has no captured GX texture")
        texture_names.append({"label": label, "index": texture_objects[descriptor]})
    if geometry_dump is not None:
        # Research-only relocated records and their bounded backing storage.
        # Native code consumes exported vertices/textures, never this PPC image.
        # The first IA8 TLUT is initialized before its in-place byte swap;
        # capture final backing bytes after all original parsing completes.
        for offset, initial in list(palette_bytes.items()):
            read = next(r for r in reversed(reads) if r["offset"]<=offset and offset+len(initial)<=r["offset"]+r["size"])
            palette_bytes[offset]=bytes(cpu.mem_read(read["target"]+offset-read["offset"],len(initial)))
        geometry_dump.update(cpu=cpu, file_offset=file_offset, texture_objects=texture_objects, texture_wraps=texture_wraps, palette_bytes=palette_bytes,
                             machine=machine, object=bytes(cpu.mem_read(OBJECT, 0x2044 if character else 48)),
                             heap=bytes(cpu.mem_read(HEAP, heap-HEAP)))
    return {"textures": textures, "reads": reads, "allocations": allocations,
            "texture_names": texture_names,
            "consumed_bytes": position, "dol_sha1": dol.sha1,
            "scope": "Actual original reader with file/heap callbacks; GX object creation and cache maintenance intercepted, no GPU rendering"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", type=Path)
    args = parser.parse_args()
    result = trace_reader(args.path)
    output = ROOT / "build/research" / (args.path.stem + "-loader-trace.json")
    output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"path": str(args.path), "textures": result["textures"], "report": str(output)}, indent=2))


if __name__ == "__main__":
    main()
