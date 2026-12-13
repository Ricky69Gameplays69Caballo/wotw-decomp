"""Recover static GMF meshes from original parsing, indexed GX arrays and transforms."""
import math
import struct
from trace_gmf import trace_reader


def recover_scene(path, loaded=None, vertex_transform=None):
    snapshot={};trace=trace_reader(path,geometry_dump=snapshot) if loaded is None else loaded[0]
    if loaded is not None:snapshot=loaded[1]
    cpu=snapshot["cpu"];heap_end=0x81400000+len(snapshot["heap"])
    def read(p,n):
        if p<0x81400000 or n<0 or p+n>heap_end:raise ValueError("Scene reference leaves original bounded heap")
        return bytes(cpu.mem_read(p,n))
    def word(p):return struct.unpack(">I",read(p,4))[0]
    count,_,geometry=struct.unpack_from(">3I",snapshot["object"])
    if not 0<count<=4096:raise ValueError("Unexpected scene geometry count")
    triangles=[];used=set();meshes=[];index_types=set();attributes=set()
    for i in range(count):
        record=read(geometry+i*156,156);node=struct.unpack_from(">I",record)[0]
        transform=struct.unpack_from(">16f",record,16)
        if not all(math.isfinite(f) and abs(f)<=100000 for f in transform):raise ValueError("Invalid scene matrix")
        groups,n=word(node+32),word(node+36)
        if n>1024:raise ValueError("Unexpected scene primitive count")
        meshes.append({"index":i,"token_hex":record[4:8][::-1].hex(),"transform":transform,"groups":n})
        for j in range(n):
            primitive=groups+j*24
            stream_pointer,_,material=struct.unpack(">3I",read(primitive,12))
            texture=snapshot["texture_objects"].get(word(material),-1)
            if texture>=0:used.add(texture)
            draw,length,array,types=struct.unpack(">4I",read(stream_pointer,16));attrs=[]
            for k in range(16):
                kind=word(types+k*8)
                if kind==255:break
                mode=word(types+k*8+4);stride,_,entries,pointer=struct.unpack(">BBHI",read(array+k*8,8))
                if mode not in (2,3) or kind not in (9,10,11,13) or not entries:raise ValueError("Unsupported scene vertex descriptor")
                attrs.append((kind,mode,stride,entries,read(pointer,stride*entries)))
                index_types.add(mode);attributes.add((kind,stride))
            if not attrs or attrs[0][0]!=9:raise ValueError("Missing scene positions")
            stream=read(draw,length);pos=0
            while pos<len(stream):
                opcode=stream[pos];pos+=1
                if not opcode:continue
                op=opcode&0xf8
                if op not in (0x80,0x90,0x98,0xa0) or pos+2>len(stream):raise ValueError(f"Unsupported/truncated scene GX primitive {opcode:#x}")
                nv=struct.unpack_from(">H",stream,pos)[0];pos+=2
                index_bytes=sum(1 if a[1]==2 else 2 for a in attrs)
                if nv<3 or nv>65535 or pos+nv*index_bytes>len(stream):raise ValueError("Truncated scene GX indices")
                vertices=[]
                for _ in range(nv):
                    values={};indices_by_kind={}
                    for kind,mode,stride,entries,data in attrs:
                        index=stream[pos] if mode==2 else struct.unpack_from(">H",stream,pos)[0];pos+=1 if mode==2 else 2
                        if index>=entries:raise ValueError("Scene index exceeds its original array")
                        indices_by_kind[kind]=index
                        raw=data[index*stride:(index+1)*stride]
                        if kind==9:
                            if stride!=6:raise ValueError("Unsupported scene position format")
                            values[kind]=struct.unpack(">3h",raw)
                        elif kind==13:
                            if stride not in (2,4):raise ValueError("Unsupported scene UV format")
                            uv=tuple(raw) if stride==2 else struct.unpack(">2h",raw)
                            values[kind]=tuple(f/(256 if stride==2 else 2048) for f in uv)
                        elif kind==11:
                            if stride==2:
                                rgb=struct.unpack(">H",raw)[0];r=rgb>>11;g=(rgb>>5)&63;b=rgb&31
                                values[kind]=((r<<3)|(r>>2),(g<<2)|(g>>4),(b<<3)|(b>>2),255)
                            elif stride in (3,4):values[kind]=tuple(raw)+( (255,) if stride==3 else ())
                            else:raise ValueError("Unsupported scene colour format")
                        elif kind==10 and stride not in (3,6):raise ValueError("Unsupported scene normal format")
                    local=values[9]
                    world=tuple(sum(local[u]*transform[u*4+axis] for u in range(3))+transform[12+axis] for axis in range(3))
                    if vertex_transform is not None:world,values=vertex_transform(i,primitive,array,attrs,values,indices_by_kind,world)
                    if not all(math.isfinite(f) and abs(f)<100000 for f in world):raise ValueError("Invalid transformed scene vertex")
                    vertices.append((*world,*values.get(13,(0,0)),*values.get(11,(255,255,255,255)),*values.get("_reference",())))
                if op==0x80:
                    if nv%4:raise ValueError("Incomplete scene quad")
                    faces=[f for v in range(0,nv,4) for f in ((v,v+1,v+2),(v,v+2,v+3))]
                elif op==0x90:
                    if nv%3:raise ValueError("Incomplete scene triangle list")
                    faces=[(v,v+1,v+2) for v in range(0,nv,3)]
                elif op==0xa0:faces=[(0,v,v+1) for v in range(1,nv-1)]
                else:faces=[(v+1,v,v+2) if v%2 else (v,v+1,v+2) for v in range(nv-2)]
                flags=struct.unpack(">I",read(primitive+20,4))[0]
                for indices in faces:
                    face=tuple(vertices[k] for k in indices)
                    a,b,c=[v[:3] for v in face];ab=[b[k]-a[k] for k in range(3)];ac=[c[k]-a[k] for k in range(3)]
                    cross=(ab[1]*ac[2]-ab[2]*ac[1],ab[2]*ac[0]-ab[0]*ac[2],ab[0]*ac[1]-ab[1]*ac[0])
                    if sum(f*f for f in cross)<1e-12:continue
                    triangles.append((i,texture,flags,face))
    selected=sorted(used);mapping={n:i for i,n in enumerate(selected)};textures=[]
    for n in selected:
        t=dict(trace["textures"][n]);t["wrap_s"],t["wrap_t"]=snapshot["texture_wraps"][n]
        if t["format"]==9 and t.get("palette_format")==0:
            partner=trace["textures"][n+1]
            if partner["data_offset"]!=t["data_offset"] or partner["palette_offset"]!=t["palette_offset"]+t["palette_entries"]*2:raise ValueError("Unexpected paired scene palette")
            t["palette_format"]=3
        textures.append(t)
    triangles=[(mesh,mapping.get(texture,0xffffffff),flags,face) for mesh,texture,flags,face in triangles]
    return {"textures":textures,"meshes":meshes,"triangles":triangles,"dol_sha1":trace["dol_sha1"],
            "consumed_bytes":trace["consumed_bytes"],"index_types":sorted(index_types),"attributes":sorted(attributes)}
