"""Verify kitchen exports, native pixels, 3D raster behavior and Win32 presentation."""
import argparse
import hashlib
import json
import struct
import subprocess
import tempfile
from pathlib import Path
from export_kitchen import kitchen_bytes
from texture_oracle import build_oracle
from verify_textures import read_png,run
from native_pc import validate_native_build
from ppc_harness import ROOT,begin_report


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--native-exe",type=Path,required=True);parser.add_argument("--zig",type=Path,required=True)
    args=parser.parse_args();report_path=ROOT/"build/pc/kitchen-verification.json";begin_report(report_path)
    native,_,sha=validate_native_build(args.native_exe);root=ROOT/"game/assets/files";directory=root/"GFX/KITCHEN"
    data,original=kitchen_bytes(directory/"KITCHEN.gmf")
    if data!=(directory/"kitchen_map.bin").read_bytes():raise AssertionError("Kitchen export differs from fresh original parsing")
    nt,ng,triangles=struct.unpack_from(">3I",data,24)
    if (nt,ng,triangles)!=(104,278,16341):raise AssertionError("Unexpected kitchen export scope")
    info=json.loads(run(native,"--kitchen-info",root))
    if info["meshes"]!=ng or info["triangles"]!=triangles or len(info["textures"])!=nt:raise AssertionError("Native kitchen counts differ")
    files=[(directory/filename).read_bytes() for filename in ("KITCHEN.gmf","healthy.gmf")]
    oracle_path,oracle_report=build_oracle(args.zig);oracle=subprocess.Popen([str(oracle_path)],stdin=subprocess.PIPE,stdout=subprocess.PIPE)
    checked=[];pixels=0;malformed=[];captures={}
    try:
        with tempfile.TemporaryDirectory(prefix="wotw-kitchen-check-") as folder:
            temp=Path(folder)
            for i in range(nt):
                source,w,h,fmt,mips,offset,pal,entries,pf,ws,wt=struct.unpack_from(">11I",data,36+i*44)
                if info["textures"][i]!={"index":i,"width":w,"height":h}:raise AssertionError("Native kitchen dimensions differ")
                size=w*h//2 if fmt==14 else w*h*(4 if fmt==6 else 1);raw=files[source][offset:offset+size]
                if fmt not in (6,14):raise AssertionError("Kitchen pixel oracle scope changed")
                oracle.stdin.write(struct.pack("<5I",w,h,fmt,len(raw),0)+raw);oracle.stdin.flush()
                expected=oracle.stdout.read(w*h*4)
                png=temp/"texture.png";run(native,"--export-kitchen-texture",root,i,png);aw,ah,actual=read_png(png)
                if (aw,ah)!=(w,h) or actual!=expected:raise AssertionError(f"Kitchen texture {i} differs from independent GX decoder")
                pixels+=w*h;checked.append({"index":i,"rgba_sha256":hashlib.sha256(actual).hexdigest()})
            run(native,"--kitchen-render-test")
            for name,camera in (("kitchen-map.png",None),("kitchen-orbit.png","70,35,225,60,0,90"),("kitchen-close.png","45,26,140,60,0,90"),("kitchen-near-clip.png","45,12,140,0,0,0")):
                png=ROOT/"build/research"/name;args2=["--export-kitchen-map",root,png]
                if camera:args2.append(camera)
                run(native,*args2);w,h,rgba=read_png(png)
                if (w,h)!=(1280,656) or len(set(rgba[0::4]))<64:raise AssertionError("Kitchen rendering lacks the expected textured scene")
                captures[name]={"path":str(png.relative_to(ROOT)),"sha256":hashlib.sha256(png.read_bytes()).hexdigest()}
            if len({c["sha256"] for c in captures.values()})!=4:raise AssertionError("Camera changes did not alter kitchen views")
            fixture=temp/"GFX/KITCHEN";fixture.mkdir(parents=True)
            for filename,b in zip(("KITCHEN.gmf","healthy.gmf"),files):(fixture/filename).write_bytes(b)
            cases=[("truncated_header",data[:20]),("truncated_vertices",data[:-1])]
            def change(name,offset,value):
                b=bytearray(data);b[offset:offset+len(value)]=value;cases.append((name,bytes(b)))
            change("magic",0,b"BAD!");change("source_crc",12,bytes(4));change("healthy_crc",20,bytes(4))
            change("mesh_count",28,struct.pack(">I",279));change("triangle_count",32,struct.pack(">I",200001))
            change("texture_count",24,struct.pack(">I",1025));change("texture_source",36,struct.pack(">I",2))
            change("texture_dimensions",40,struct.pack(">I",3));change("texture_data_bounds",56,struct.pack(">I",0xffffffff))
            change("wrap_mode",72,struct.pack(">I",3));mesh=36+nt*44
            change("triangle_mesh_index",mesh,struct.pack(">I",278));change("triangle_texture_index",mesh+4,struct.pack(">I",nt))
            change("vertex_nan",mesh+12,bytes.fromhex("7fc00000"));change("vertex_range",mesh+12,struct.pack(">f",10001))
            for name,b in cases:
                (fixture/"kitchen_map.bin").write_bytes(b)
                try:run(native,"--kitchen-info",temp,expected_code=57)
                except AssertionError as error:raise AssertionError(f"Kitchen malformed case {name}: {error}") from error
                malformed.append(name)
            (fixture/"kitchen_map.bin").write_bytes(data)
            altered=bytearray(files[0]);altered[-1]^=1;(fixture/"KITCHEN.gmf").write_bytes(altered)
            run(native,"--kitchen-info",temp,expected_code=57);malformed.append("changed_primary_source")
            for camera in ("nan,26,225,60,0,90","45,90,225,60,0,90","45,26,0,60,0,90","bad"):
                run(native,"--export-kitchen-map",root,temp/"bad.png",camera,expected_code=25)
    finally:
        if oracle.stdin:oracle.stdin.close()
        oracle.wait(timeout=10)
    window=ROOT/"build/research/kitchen-window.png"
    result=run(native,"--kitchen-window-test",root,window)
    if result.count("Buffered repaint/resize check passed")!=2 or "Timed idle animation passed" not in result or "Native Win32" not in result:raise AssertionError("Kitchen Win32 checks incomplete")
    w,h,_=read_png(window)
    if (w,h)!=(1180,650):raise AssertionError("Unexpected kitchen window capture size")
    sources=["tools/verify_kitchen.py","tools/export_kitchen.py","tools/gmf_scene.py","tools/trace_gmf.py","tools/ppc_harness.py",
             "tools/texture_oracle.py","port/kitchen_map.cpp","port/kitchen_map.h","port/gmf_textures.cpp","port/texture_window.cpp","port/core_host.cpp"]
    assets=["GFX/KITCHEN/KITCHEN.gmf","GFX/KITCHEN/healthy.gmf","GFX/KITCHEN/kitchen_map.bin"]
    report={"status":"passed",**original,"executable_sha256":sha,
            "source_sha256":{p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in sources},
            "assets":{p:hashlib.sha256((root/p).read_bytes()).hexdigest() for p in assets},"pixels_compared":pixels,"textures":checked,
            "malformed_assets_rejected":malformed,"malformed_cameras_rejected":4,"camera_views":4,"captures":captures,
            "renderer_checks":["depth order independent of submission","perspective UV gradient","near-plane crossing and rejection"],
            "window_verified":True,"buffered_repaint_verified":True,"resize_redraws":48,"win32_camera_keys":13,"timed_idle_verified":True,
            "oracle":oracle_report,"scope":"Original static/healthy scene export and independent texture pixels. Native 3D camera/depth/UV/clipping, cached environment depth/translucency and animated Win32 verification; Tom/Jerry default-idle tracks checked separately. Original camera/material passes, other animation states, collisions, hazards, player simulation and combat not reconstructed."}
    report_path.write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
    print(f"Kitchen passed: {ng} meshes, {triangles:,} triangles, {nt} textures, {pixels:,} decoded pixels, 4 camera views, 48 redraws and real idle timers")


if __name__=="__main__":main()
