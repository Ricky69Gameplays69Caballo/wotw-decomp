"""Export the original static kitchen scene for native 3D presentation."""
import hashlib
import json
import struct
import zlib
from gmf_scene import recover_scene
from ppc_harness import ROOT


def kitchen_bytes(path):
    scene=recover_scene(path)
    if len(scene["meshes"])!=265:raise ValueError("Unexpected kitchen geometry count")
    healthy_path=path.parent/"healthy.gmf";healthy=recover_scene(healthy_path)
    if len(healthy["meshes"])!=13:raise ValueError("Unexpected healthy kitchen geometry count")
    nt=len(scene["textures"])
    triangles=scene["triangles"]+[(mesh+265,texture+nt if texture!=0xffffffff else texture,flags,vertices)
                                  for mesh,texture,flags,vertices in healthy["triangles"]]
    body=bytearray()
    for source,group in enumerate((scene,healthy)):
      for t in group["textures"]:
        body.extend(struct.pack(">11I",source,t["width"],t["height"],t["format"],int(t["mipmaps"]),t["data_offset"],
                                t.get("palette_offset",0),t.get("palette_entries",0),t.get("palette_format",0),t["wrap_s"],t["wrap_t"]))
    for mesh,texture,flags,vertices in triangles:
        body.extend(struct.pack(">3I",mesh,texture,flags))
        for vertex in vertices:body.extend(struct.pack(">5f4B",*vertex))
    source=path.read_bytes()
    secondary=healthy_path.read_bytes()
    header=b"WKM2"+struct.pack(">8I",36+len(body),len(source),zlib.crc32(source),len(secondary),zlib.crc32(secondary),
                              nt+len(healthy["textures"]),278,len(triangles))
    report={"dol_sha1":scene["dol_sha1"],"source_sha256":hashlib.sha256(source).hexdigest(),"source_bytes":len(source),
            "consumed_bytes":scene["consumed_bytes"]+healthy["consumed_bytes"],"mesh_count":278,"texture_count":nt+len(healthy["textures"]),
            "triangles":len(triangles),"index_types":scene["index_types"],"attributes":scene["attributes"],
            "healthy_sha256":hashlib.sha256(secondary).hexdigest(),
            "scope":"Original KITCHEN.gmf scene and healthy.gmf authored poses, colours/textures exported after original bounded parsing; environment simulation and original camera not executed"}
    return header+body,report


if __name__=="__main__":
    path=ROOT/"game/assets/files/GFX/KITCHEN/KITCHEN.gmf"
    data,report=kitchen_bytes(path);(path.parent/"kitchen_map.bin").write_bytes(data)
    (ROOT/"build/research/kitchen-export.json").write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(report,indent=2))
