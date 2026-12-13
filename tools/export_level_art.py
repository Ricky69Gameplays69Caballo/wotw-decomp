"""Recover the LEVEL.gmf card meshes through the original bounded GDS reader.

The ignored export contains texture offsets and vertices, not a PPC image.
Runtime texture decoding and triangle composition are native C++.
"""
import hashlib
import json
import math
import struct
import zlib
from trace_gmf import trace_reader, OBJECT
from ppc_harness import ROOT
from dol import Dol

LEVEL_CODES = ("KT", "HH", "SC", "SH", "CB", "BQ", "BH", "SK", "LB", "WT", "BX", "MK", "HL")


def level_art_bytes(path):
    snapshot = {}
    trace = trace_reader(path, geometry_dump=snapshot)
    cpu = snapshot["cpu"]
    def read(p, size):
        if p < 0x81400000 or size < 0 or p+size > 0x81400000+len(snapshot["heap"]):
            raise ValueError("Geometry reference leaves the captured research heap")
        return bytes(cpu.mem_read(p, size))
    def word(p):
        return struct.unpack(">I", read(p, 4))[0]
    count, _, pointer = struct.unpack_from(">3I", snapshot["object"])
    if count != 58:
        raise ValueError("Unexpected level geometry count")
    meshes, used = [], set()
    for i in range(count):
        record = read(pointer+i*156, 156)
        name = record[4:8][::-1].decode("ascii")
        node = struct.unpack_from(">I", record)[0]
        # Each layer's recovered scale is retained. The original settled menu
        # resets all layer X/Y translations to zero (80012C74..80012CDC).
        scale = struct.unpack_from(">f", record, 16)[0]
        if not 0 < scale <= 1 or any(struct.unpack_from(">f", record, q)[0] != scale for q in (36,56)):
            raise ValueError("Unexpected level layer transform")
        groups, groups_count = word(node+32), word(node+36)
        if not 0 < groups_count <= 16:
            raise ValueError("Unexpected primitive group count")
        triangles = []
        for group in range(groups_count):
            primitive = groups+group*24
            mesh, _, material = struct.unpack(">3I", read(primitive,12))
            texture = snapshot["texture_objects"][word(material)]
            used.add(texture)
            draw, draw_bytes, attr_data, attr_types = struct.unpack(">4I", read(mesh,16))
            attrs = []
            for k in range(16):
                kind = word(attr_types+k*8)
                if kind == 255:
                    break
                stride, flags, entries, vertices = struct.unpack(">BBHI",read(attr_data+k*8,8))
                attrs.append((kind,stride,entries,read(vertices,stride*entries)))
            if [a[0] for a in attrs] != [9,13] or attrs[0][1] != 6 or attrs[1][1] not in (2,4):
                raise ValueError(f"Unsupported card attributes: {name}")
            stream, pos = read(draw,draw_bytes), 0
            while pos < len(stream):
                opcode = stream[pos];pos += 1
                if opcode == 0:
                    continue # GX display-list alignment padding
                if opcode & 0xf8 not in (0x90,0x98):
                    raise ValueError(f"Unsupported card primitive: {opcode:#x}")
                n = struct.unpack_from(">H",stream,pos)[0];pos += 2
                if n < 3 or n > 1024 or pos+n*2 > len(stream):
                    raise ValueError("Truncated/invalid GX card stream")
                vertices = []
                for _ in range(n):
                    indices = stream[pos:pos+2];pos += 2
                    values = []
                    for (_,stride,entries,data),index in zip(attrs,indices):
                        if index >= entries:
                            raise ValueError("Card vertex index exceeds its array")
                        raw = data[index*stride:(index+1)*stride]
                        values.append(struct.unpack(">3h",raw) if stride==6 else
                                      struct.unpack(">2h",raw) if stride==4 else tuple(raw))
                    x,y,z = values[0]
                    if abs(z) > 2:
                        raise ValueError("This export supports flat level cards only")
                    uv_scale = 2048 if attrs[1][1]==4 else 256
                    vertices.append((x*scale,y*scale,values[1][0]/uv_scale,values[1][1]/uv_scale))
                indices = range(0,n,3) if opcode & 0xf8 == 0x90 else range(n-2)
                for j in indices:
                    if j+2 >= n:
                        raise ValueError("Incomplete triangle list")
                    v = vertices[j:j+3]
                    if len(set(v)) < 3:
                        continue # strip connector degenerates
                    if not all(math.isfinite(f) for vertex in v for f in vertex):
                        raise ValueError("Non-finite card vertex")
                    triangles.append((texture, v))
        meshes.append((name,triangles))
    textures = sorted(used)
    mapping = {original:i for i,original in enumerate(textures)}
    source = path.read_bytes()
    dol = Dol(ROOT/"baserom.dol")
    sky_types = dol.read(0x80173790,13)
    sky_rows = struct.unpack(">3i",dol.read(0x8017379c,12))
    if any(t>2 for t in sky_types):
        raise ValueError("Unexpected original sky row")
    # SetSky + the UV iterator shift a settled sky by half the row delta,
    # then the GX S16 UV attribute supplies eleven fractional bits.
    body = bytearray(struct.pack(">13f",*((sky_rows[t]-sky_rows[0])//2/2048 for t in sky_types)))
    for i in textures:
        t = trace["textures"][i]
        palette_format = t.get("palette_format",0)
        if t["format"]==9 and palette_format==0:
            # LEVEL uses two IA8 GX objects for a full RGBA palette. The
            # original loader byte-swaps each RG / BA pair at 800B3C08/14.
            # Store the first original file offset and a native pair marker.
            partner = trace["textures"][i+1]
            if partner["data_offset"]!=t["data_offset"] or partner["palette_offset"]!=t["palette_offset"]+512:
                raise ValueError("Unexpected dual IA8 card palette")
            palette_format = 3 # WLA1 RG + BA arrays, not a GX TLUT enum
        body.extend(struct.pack(">10I",t["width"],t["height"],t["format"],int(t["mipmaps"]),t["data_offset"],
                                t.get("palette_offset",0),t.get("palette_entries",0),palette_format,
                                *snapshot["texture_wraps"][i]))
    for name,triangles in meshes:
        body.extend(name.encode("ascii")+struct.pack(">I",len(triangles)))
        for texture,vertices in triangles:
            body.extend(struct.pack(">I12f",mapping[texture],*(f for v in vertices for f in v)))
    result = b"WLA1"+struct.pack(">5I",24+len(body),len(source),zlib.crc32(source),len(textures),len(meshes))+body
    names = {name for name,_ in meshes}
    if any(code+suffix not in names for code in LEVEL_CODES for suffix in ("bk","md","fg","tt")) or "skye" not in names:
        raise ValueError("Missing level artwork layer")
    return result, {"dol_sha1":trace["dol_sha1"],"source_sha256":hashlib.sha256(source).hexdigest(),
                    "source_bytes":len(source),"consumed_bytes":trace["consumed_bytes"],
                    "texture_count":len(textures),"mesh_count":len(meshes),
                    "triangle_count":sum(len(t) for _,t in meshes),
                    "scope":"Original GDS parsing and relocated GX indices/arrays; static native card export, no original GPU rendering"}


if __name__ == "__main__":
    path = ROOT/"game/assets/files/GFX/FE/LEVEL.gmf"
    data, report = level_art_bytes(path)
    (path.parent/"level_art.bin").write_bytes(data)
    (ROOT/"build/research/level-art-export.json").write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(report,indent=2))
