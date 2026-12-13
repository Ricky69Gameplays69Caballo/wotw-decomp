"""Recover original detailed Tom/Jerry meshes and default idle joint tracks."""
import hashlib
import json
import math
import struct
import zlib
from trace_gmf import trace_reader, OBJECT
from gmf_scene import recover_scene
from ppc_harness import ROOT

CHARACTERS=("TOM/tom.GCD","JERRY/JERRY.GCD")

def character_bytes(path,verify_skin=False,animation_id=12,frame=0,idle_dump=None):
    snapshot={};trace=trace_reader(path,geometry_dump=snapshot,character=True)
    cpu=snapshot["cpu"];machine=snapshot["machine"]
    bones,animations=struct.unpack_from(">2H",snapshot["object"],48)
    if bones!=44 or not 0<animations<=128:raise ValueError("Unexpected original character skeleton")
    machine.functions.update(frame=(0x800b0914,"gpr"),joints=(0x800b08ec,None),animation=(0x800af42c,"gpr"))
    machine.symbols.update({k:v[0] for k,v in machine.functions.items()})
    animation_index=machine.call("animation",OBJECT,animation_id)
    if animation_index>=animations:raise ValueError("Original animation ID is missing")
    cpu.mem_write(0x81205000,struct.pack(">fhhf",frame,-1,0,0))
    if machine.call("frame",0x81204000,OBJECT,animation_index,0x81205000)!=1:raise ValueError("Original frame construction failed")
    machine.call("joints",0x81208000,OBJECT,0x81204000,0,instruction_budget=1000000)
    matrices=[struct.unpack(">16f",cpu.mem_read(0x81208000+i*64,64)) for i in range(bones)]
    geometry=struct.unpack_from(">I",snapshot["object"],8)[0]
    scales=[]
    for i in range(2):
        matrix=struct.unpack(">16f",cpu.mem_read(geometry+i*156+16,64));scales.append(matrix[0])
        # GMF character translations are uninitialized until instance rendering.
        # Skinning supplies the real pose; these are not authored scene positions.
        cpu.mem_write(geometry+i*156+64,bytes(12))
    heap_end=0x81400000+len(snapshot["heap"])
    def read(p,n):
        if p<0x81400000 or p+n>heap_end:raise ValueError("Character reference leaves bounded heap")
        return bytes(cpu.mem_read(p,n))
    skin_oracles={};skin_vertices=set();max_skin_error=0;skin_sources=[];source_indices={}
    def pose(mesh,primitive,array,attrs,values,indices,unused):
        nonlocal max_skin_error
        index=indices[9];extra=array+len(attrs)*8
        pointers=struct.unpack(">I",read(extra+4,4))[0],struct.unpack(">I",read(extra+12,4))[0]
        joints=read(pointers[0]+index*3,3);weights=read(pointers[1]+index*3,3)
        if sum(weights)!=255 or any(j>=bones and j!=255 for j in joints):raise ValueError("Invalid original skin weights")
        local=[f*scales[mesh] for f in values[9]]
        world=[0.0]*3;normal=[0.0]*3
        normal_attr=next(a for a in attrs if a[0]==10)
        ni=indices[10];raw=normal_attr[4][ni*normal_attr[2]:(ni+1)*normal_attr[2]]
        n=struct.unpack(">3b" if len(raw)==3 else ">3h",raw)
        length=math.sqrt(sum(f*f for f in n));n=[f/length for f in n] if length else [0,1,0]
        for joint,weight in zip(joints,weights):
            if not weight:continue
            if joint==255:raise ValueError("Nonzero missing joint weight")
            m=matrices[joint]
            for axis in range(3):
                world[axis]+=weight/255*(sum(local[u]*m[u*4+axis] for u in range(3))+m[12+axis])
                normal[axis]+=weight/255*sum(n[u]*m[u*4+axis] for u in range(3))
        length=math.sqrt(sum(f*f for f in normal));light=sum(normal[k]*(-.4,.85,.35)[k] for k in range(3))/length if length else 0
        shade=round(255*(.62+.38*max(0,min(1,light))))
        values[11]=(shade,shade,shade,255)
        if idle_dump is not None and mesh==0:
            key=(array,indices[9],indices[10])
            if key not in source_indices:
                source_indices[key]=len(skin_sources);skin_sources.append((*local,*n,*joints,*weights))
            values["_reference"]=(source_indices[key],)
        if verify_skin and mesh==0:
            if array not in skin_oracles:
                from trace_character_skin import original_skin
                skin_oracles[array]=original_skin(snapshot,array,len(attrs),attrs[0][3],scales[mesh])
            difference=max(abs(world[k]-skin_oracles[array][index][k]) for k in range(3))
            if difference>0.00002:raise AssertionError(f"Character vertex {index} differs from original skin kernel by {difference}")
            max_skin_error=max(max_skin_error,difference);skin_vertices.add((array,index))
        return tuple(world),values
    scene=recover_scene(path,loaded=(trace,snapshot),vertex_transform=pose)
    triangles=[t for t in scene["triangles"] if t[0]==0]
    textures=scene["textures"]
    body=bytearray()
    for t in textures:
        body.extend(struct.pack(">10I",t["width"],t["height"],t["format"],int(t["mipmaps"]),t["data_offset"],
                                t.get("palette_offset",0),t.get("palette_entries",0),t.get("palette_format",0),t["wrap_s"],t["wrap_t"]))
    for mesh,texture,flags,vertices in triangles:
        body.extend(struct.pack(">3I",mesh,texture,flags))
        for vertex in vertices:body.extend(struct.pack(">5f4B",*vertex[:9]))
    source=path.read_bytes()
    vertices=[v for t in triangles for v in t[3]]
    bounds=[min(v[k] for v in vertices) for k in range(3)]+[max(v[k] for v in vertices) for k in range(3)]
    data=b"WCM1"+struct.pack(">7I",32+len(body),len(source),zlib.crc32(source),len(textures),len(triangles),bones,animation_id)+body
    report={"source_sha256":hashlib.sha256(source).hexdigest(),"source_bytes":len(source),"dol_sha1":trace["dol_sha1"],
            "consumed_bytes":trace["consumed_bytes"],"joints":bones,"animations":animations,"animation_id":animation_id,"animation_index":animation_index,"frame":frame,
            "textures":len(textures),"triangles":len(triangles),"bounds":bounds,
            "skin_vertices_compared":len(skin_vertices),"max_skin_error":max_skin_error,
            "scope":"Original character loader/frame constructor/joint matrices; detailed idle pose and approximate directional shading"}
    if idle_dump is not None:
        idle_dump.update(snapshot=snapshot,animation_index=animation_index,skin_sources=skin_sources,
                         skin_keys=list(source_indices),vertex_indices=[v[9] for t in triangles for v in t[3]])
    return data,report

def idle_bytes(path,model,loaded):
    snapshot=loaded["snapshot"];cpu=snapshot["cpu"];machine=snapshot["machine"]
    ap=struct.unpack_from(">I",snapshot["object"],56)[0];index=loaded["animation_index"]
    source_frames=struct.unpack(">H",cpu.mem_read(ap+index*16+4,2))[0]
    # Normal idle state 9 uses ID 12 + carried-object variant (zero here).
    # Process advances by 30 / 60, restarting above N - step - 0.1.
    samples=source_frames*2-1;body=bytearray()
    for vertex in loaded["skin_sources"]:body.extend(struct.pack(">6f6B2x",*vertex))
    for i in loaded["vertex_indices"]:body.extend(struct.pack(">I",i))
    for i in range(samples):
        cpu.mem_write(0x81205000,struct.pack(">fhhf",i*.5,-1,0,0))
        machine.call("frame",0x81204000,OBJECT,index,0x81205000)
        machine.call("joints",0x81208000,OBJECT,0x81204000,0,instruction_budget=1000000)
        body.extend(cpu.mem_read(0x81208000,44*64))
    source=path.read_bytes()
    header=b"WCA1"+struct.pack(">11I",48+len(body),len(source),zlib.crc32(source),len(model),zlib.crc32(model),12,
                              source_frames,60,samples,len(loaded["skin_sources"]),len(loaded["vertex_indices"]))
    return header+body,{"animation_id":12,"source_frames":source_frames,"sample_rate":60,"samples":samples,
                       "skin_vertices":len(loaded["skin_sources"]),"duration_seconds":samples/60}

if __name__=="__main__":
    reports={}
    for relative in CHARACTERS:
        path=ROOT/"game/assets/files/GFX/CAST"/relative
        loaded={};data,report=character_bytes(path,idle_dump=loaded);path.with_suffix(".wcm").write_bytes(data)
        motion,idle=idle_bytes(path,data,loaded);path.with_suffix(".wca").write_bytes(motion)
        reports[path.stem]={**report,"idle":idle}
    (ROOT/"build/research/character-export.json").write_text(json.dumps(reports,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(reports,indent=2))
