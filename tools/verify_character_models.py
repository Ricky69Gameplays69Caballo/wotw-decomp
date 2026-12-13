"""Verify original skinned model positions, native texture pixels and model loading."""
import argparse
import hashlib
import json
import struct
import subprocess
import tempfile
from pathlib import Path
from export_characters import character_bytes,idle_bytes,CHARACTERS
from texture_oracle import build_oracle
from verify_textures import run,read_png
from native_pc import validate_native_build
from ppc_harness import ROOT,begin_report

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--native-exe",type=Path,required=True);parser.add_argument("--zig",type=Path,required=True)
    args=parser.parse_args();report_path=ROOT/"build/pc/character-model-verification.json";begin_report(report_path)
    native,_,sha=validate_native_build(args.native_exe);root=ROOT/"game/assets/files"
    info=json.loads(run(native,"--character-info",root))
    if (info["characters"],info["tom_triangles"],info["jerry_triangles"],info["environment_triangles"],info["total_triangles"])!=(2,6383,5258,16341,27982):raise AssertionError("Native character scope differs")
    oracle_path,oracle_report=build_oracle(args.zig)
    oracle=subprocess.Popen([str(oracle_path)],stdin=subprocess.PIPE,stdout=subprocess.PIPE)
    reports={};textures=[];pixels=0;malformed=[];captures={};files=[];first=104
    try:
        with tempfile.TemporaryDirectory(prefix="wotw-character-check-") as folder:
            temp=Path(folder)
            for relative in CHARACTERS:
                path=root/"GFX/CAST"/relative;loaded={};data,original=character_bytes(path,verify_skin=True,idle_dump=loaded)
                if data!=path.with_suffix(".wcm").read_bytes():raise AssertionError("Character export differs from fresh original loading/skinning")
                motion,idle=idle_bytes(path,data,loaded)
                if motion!=path.with_suffix(".wca").read_bytes():raise AssertionError("Idle track differs from original frame/joint evaluation")
                original["idle"]=idle
                reports[path.stem]=original;files.append((path.relative_to(root).as_posix(),data))
                raw=path.read_bytes();nt=struct.unpack_from(">I",data,16)[0]
                for i in range(nt):
                    w,h,fmt,mips,offset,pal,entries,pf,ws,wt=struct.unpack_from(">10I",data,32+i*40)
                    compressed=raw[offset:offset+w*h//2]
                    oracle.stdin.write(struct.pack("<5I",w,h,fmt,len(compressed),0)+compressed);oracle.stdin.flush()
                    expected=oracle.stdout.read(w*h*4);png=temp/"texture.png"
                    run(native,"--export-character-texture",root,first+i,png);aw,ah,actual=read_png(png)
                    if (aw,ah)!=(w,h) or actual!=expected:raise AssertionError("Character texture differs from independent GX decoder")
                    textures.append({"index":first+i,"width":w,"height":h,"rgba_sha256":hashlib.sha256(actual).hexdigest()});pixels+=w*h
                first+=nt
            if info["textures"]!=[{"index":t["index"],"width":t["width"],"height":t["height"]} for t in textures]:raise AssertionError("Native model texture dimensions differ")
            for index,name in ((0,"tom-model.png"),(1,"jerry-model.png")):
                png=ROOT/"build/research"/name;run(native,"--export-character-model",root,index,png)
                w,h,rgba=read_png(png)
                foreground=sum(rgba[p:p+3]!=bytes((34,48,70)) for p in range(0,len(rgba),4))
                if (w,h)!=(1280,656) or foreground<20000:raise AssertionError("Original character mesh is not visibly rendered")
                captures[name]={"path":str(png.relative_to(ROOT)),"sha256":hashlib.sha256(png.read_bytes()).hexdigest(),"foreground_pixels":foreground}
            png=ROOT/"build/research/kitchen-characters.png";run(native,"--export-kitchen-map",root,png)
            captures[png.name]={"path":str(png.relative_to(ROOT)),"sha256":hashlib.sha256(png.read_bytes()).hexdigest()}
            assets=["GFX/KITCHEN/KITCHEN.gmf","GFX/KITCHEN/healthy.gmf","GFX/KITCHEN/kitchen_map.bin"]
            for relative,data in files:assets.extend((relative,*(str(Path(relative).with_suffix(suffix)).replace("\\","/") for suffix in (".wcm",".wca",".wcb"))))
            for relative in assets:
                dest=temp/relative;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes((root/relative).read_bytes())
            run(native,"--character-info",temp)
            for relative,data in files:
                fixture=(temp/relative).with_suffix(".wcm");nt=struct.unpack_from(">I",data,16)[0]
                cases=[("truncated_header",data[:20]),("truncated_mesh",data[:-1])]
                def change(name,offset,value):
                    b=bytearray(data);b[offset:offset+len(value)]=value;cases.append((name,bytes(b)))
                change("magic",0,b"BAD!");change("source_crc",12,bytes(4));change("texture_count",16,struct.pack(">I",99))
                change("triangle_count",20,struct.pack(">I",0xffffffff));change("joint_count",24,struct.pack(">I",45));change("pose",28,struct.pack(">I",1))
                change("dimensions",32,struct.pack(">I",3));change("format",40,struct.pack(">I",6));change("data_bounds",48,struct.pack(">I",0xffffffff))
                change("wrap",64,struct.pack(">I",3));at=32+nt*40
                change("mesh_index",at,struct.pack(">I",1));change("texture_index",at+4,struct.pack(">I",nt))
                change("texture_index_overflow",at+4,struct.pack(">I",0xffffffff))
                change("vertex_nan",at+12,bytes.fromhex("7fc00000"));change("vertex_range",at+12,struct.pack(">f",51))
                for name,b in cases:
                    fixture.write_bytes(b);run(native,"--character-info",temp,expected_code=57);malformed.append(relative+":"+name)
                fixture.write_bytes(data);source=temp/relative;original=source.read_bytes();bad=bytearray(original);bad[-1]^=1
                source.write_bytes(bad);run(native,"--character-info",temp,expected_code=57);malformed.append(relative+":changed_source");source.write_bytes(original)
                fixture.unlink();run(native,"--character-info",temp,expected_code=57);malformed.append(relative+":missing_model");fixture.write_bytes(data)
                fixture=(temp/relative).with_suffix(".wca");motion=fixture.read_bytes();nv=struct.unpack_from(">I",motion,40)[0];nc=struct.unpack_from(">I",motion,44)[0]
                cases=[("truncated_motion",motion[:-1])]
                def change(name,offset,value):
                    b=bytearray(motion);b[offset:offset+len(value)]=value;cases.append((name,bytes(b)))
                change("motion_magic",0,b"BAD!");change("motion_source_crc",12,bytes(4));change("motion_model_crc",20,bytes(4))
                change("idle_id",24,struct.pack(">I",0));change("source_frames",28,struct.pack(">I",0));change("sample_rate",32,struct.pack(">I",0))
                change("sample_count",36,struct.pack(">I",1000));change("skin_vertex_count",40,struct.pack(">I",0xffffffff));change("corner_count",44,struct.pack(">I",0xffffffff))
                change("bind_vertex_nan",48,bytes.fromhex("7fc00000"));change("bind_vertex_range",48,struct.pack(">f",51))
                change("normal_nan",60,bytes.fromhex("7fc00000"));change("joint_index",72,bytes((44,)));change("weights",75,bytes((0,0,0)))
                change("corner_index",48+nv*32,struct.pack(">I",nv));at=48+nv*32+nc*4
                change("joint_matrix_nan",at,bytes.fromhex("7fc00000"));change("joint_matrix_range",at,struct.pack(">f",101))
                change("joint_matrix_affine",at+60,struct.pack(">f",0))
                for name,b in cases:
                    fixture.write_bytes(b);run(native,"--character-info",temp,expected_code=57);malformed.append(relative+":"+name)
                fixture.unlink();run(native,"--character-info",temp,expected_code=57);malformed.append(relative+":missing_motion");fixture.write_bytes(motion)
            for index in ("-1","2","bad","0,nan","0,-1","1,1e30","0,0junk"):
                run(native,"--export-character-model",root,index,temp/"bad.png",expected_code=25)
            for index in ("-1","103","110","bad"):
                run(native,"--export-character-texture",root,index,temp/"bad.png",expected_code=25)
    finally:
        oracle.stdin.close();oracle.wait(timeout=10)
    sources=["tools/verify_character_models.py","tools/export_characters.py","tools/trace_character_skin.py","tools/gmf_scene.py","tools/trace_gmf.py",
             "tools/ppc_harness.py","tools/texture_oracle.py","port/kitchen_map.cpp","port/kitchen_map.h","port/core_host.cpp","port/gmf_textures.cpp"]
    report={"status":"passed","dol_sha1":reports["tom"]["dol_sha1"],"executable_sha256":sha,"characters":reports,
            "source_sha256":{p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in sources},
            "assets":{p:hashlib.sha256((root/p).read_bytes()).hexdigest() for p in assets},"pixels_compared":pixels,"textures":textures,
            "skin_vertices_compared":sum(r["skin_vertices_compared"] for r in reports.values()),"malformed_assets_rejected":malformed,
            "invalid_indices_rejected":11,"captures":captures,
            "scope":"Two detailed original 3D models with native skinned default-idle playback on the kitchen floor, original frame/joint tracks and scalar skin-kernel comparisons, independent texture pixels; approximate lighting, fixed placement, roster spawning, facial morphs, other animation states, player control, collision and combat pending"}
    report_path.write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
    print(f"Character models passed: 2 models, {report['skin_vertices_compared']:,} original skin vertices, {pixels:,} texture pixels, {len(malformed)} rejected malformed assets")

if __name__=="__main__":main()
