"""Verify original card exports, native texture pixels, cards and malformed data."""
import argparse
import hashlib
import json
import struct
import subprocess
import tempfile
from pathlib import Path
from export_level_art import level_art_bytes
from trace_gmf import trace_reader
from texture_oracle import build_oracle
from verify_textures import read_png, run
from native_pc import validate_native_build
from ppc_harness import ROOT, begin_report


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--native-exe",type=Path,required=True)
    parser.add_argument("--zig",type=Path,required=True)
    args=parser.parse_args()
    output=ROOT/"build/pc/level-art-verification.json";begin_report(output)
    native,_,sha=validate_native_build(args.native_exe)
    root=ROOT/"game/assets/files";path=root/"GFX/FE/LEVEL.gmf";source=path.read_bytes()
    data,trace_report=level_art_bytes(path)
    if data!=(path.parent/"level_art.bin").read_bytes():raise AssertionError("Level export differs from the original loader")
    snapshot={};trace_reader(path,geometry_dump=snapshot)
    nt,ng=struct.unpack_from(">2I",data,16)
    if (nt,ng,trace_report["triangle_count"])!=(73,58,200):raise AssertionError("Unexpected artwork scope")
    info=json.loads(run(native,"--level-art-info",root))
    if info["mesh_count"]!=ng or info["triangle_count"]!=200 or len(info["textures"])!=nt:raise AssertionError("Native mesh/texture counts differ")
    oracle_path,oracle_report=build_oracle(args.zig)
    oracle=subprocess.Popen([str(oracle_path)],stdin=subprocess.PIPE,stdout=subprocess.PIPE)
    pixels=0;checked=[];cards=[];malformed=[]
    try:
        with tempfile.TemporaryDirectory(prefix="wotw-level-art-") as directory:
            temp=Path(directory)
            def decode(w,h,fmt,raw,palette=b"",tlut=2):
                encoded=fmt|((tlut+1)<<16)
                oracle.stdin.write(struct.pack("<5I",w,h,encoded,len(raw),len(palette))+raw+palette);oracle.stdin.flush()
                result=oracle.stdout.read(w*h*4)
                if len(result)!=w*h*4:raise AssertionError("Short independent decoder response")
                return result
            for i in range(nt):
                w,h,fmt,mips,offset,pal,entries,pf,wrap_s,wrap_t=struct.unpack_from(">10I",data,76+i*40)
                if info["textures"][i]!={"index":i,"width":w,"height":h}:raise AssertionError("Native texture dimensions differ")
                size=w*h//2 if fmt==14 else w*h*(4 if fmt==6 else 1)
                raw=source[offset:offset+size]
                palette=source[pal:pal+entries*2] if fmt==9 else b""
                if fmt==9 and pf==3:
                    second=source[pal+entries*2:pal+entries*4]
                    # These are the actual original GX TLUT bytes after the
                    # game's pair-wise swaps, independently decoded as IA8.
                    first_gx=snapshot["palette_bytes"][pal];second_gx=snapshot["palette_bytes"][pal+entries*2]
                    if first_gx!=b"".join(palette[j:j+2][::-1] for j in range(0,len(palette),2)) or second_gx!=b"".join(second[j:j+2][::-1] for j in range(0,len(second),2)):
                        raise AssertionError("Original dual-palette conversion differs")
                    rg=decode(w,h,fmt,raw,first_gx,0);ba=decode(w,h,fmt,raw,second_gx,0)
                    reference=bytearray(w*h*4)
                    reference[0::4]=rg[0::4];reference[1::4]=rg[3::4];reference[2::4]=ba[0::4];reference[3::4]=ba[3::4]
                else:reference=decode(w,h,fmt,raw,palette,pf)
                png=temp/"texture.png";run(native,"--export-level-texture",root,i,png)
                aw,ah,actual=read_png(png)
                if (aw,ah)!=(w,h) or actual!=reference:raise AssertionError(f"Level texture {i} differs from the independent GX decoder")
                pixels+=w*h;checked.append({"index":i,"width":w,"height":h,"rgba_sha256":hashlib.sha256(actual).hexdigest()})
            for level in range(13):
                png=ROOT/"build/research"/f"level-card-{level:02}.png"
                run(native,"--export-level-card",root,level,png);w,h,rgba=read_png(png)
                if (w,h)!=(1280,656) or not any(rgba[(146*1280)*4:(508*1280)*4]):raise AssertionError("Invalid card rendering")
                cards.append({"level":level,"path":str(png.relative_to(ROOT)),"sha256":hashlib.sha256(png.read_bytes()).hexdigest()})
            if len({c["sha256"] for c in cards})!=13:raise AssertionError("Card cycling produced duplicate illustrations")
            fixture=temp/"GFX/FE";fixture.mkdir(parents=True);(fixture/"LEVEL.gmf").write_bytes(source)
            cases=[]
            def change(name,at,value):
                b=bytearray(data);b[at:at+len(value)]=value;cases.append((name,bytes(b)))
            cases.append(("truncated_header",data[:18]));cases.append(("truncated_vertices",data[:-1]))
            change("magic",0,b"BAD!");change("source_crc",12,bytes(4));change("mesh_count",20,struct.pack(">I",59))
            change("texture_count",16,struct.pack(">I",1000));change("sky_nan",24,bytes.fromhex("7fc00000"))
            change("texture_dimensions",76,struct.pack(">I",3));change("texture_data_bounds",76+16,struct.pack(">I",0xffffffff))
            change("wrap_mode",76+32,struct.pack(">I",3))
            paired=next(i for i in range(nt) if struct.unpack_from(">I",data,76+i*40+28)[0]==3)
            change("paired_palette_bounds",76+paired*40+20,struct.pack(">I",len(source)-512))
            mesh=76+nt*40;change("triangle_texture_index",mesh+8,struct.pack(">I",nt))
            change("vertex_nan",mesh+12,bytes.fromhex("7fc00000"));change("missing_layer",mesh+224,b"FAIL")
            for name,b in cases:
                (fixture/"level_art.bin").write_bytes(b)
                try:run(native,"--level-art-info",temp,expected_code=56)
                except AssertionError as error:raise AssertionError(f"Malformed level art case {name}: {error}") from error
                malformed.append(name)
            (fixture/"level_art.bin").write_bytes(data)
            altered=bytearray(source);altered[-1]^=1;(fixture/"LEVEL.gmf").write_bytes(altered)
            run(native,"--level-art-info",temp,expected_code=56);malformed.append("changed_source_file")
            for index in ("-1","13","bad"):
                run(native,"--export-level-card",root,index,temp/"bad.png",expected_code=25)
    finally:
        if oracle.stdin:oracle.stdin.close()
        oracle.wait(timeout=10)
    sources=["tools/verify_level_art.py","tools/export_level_art.py","tools/trace_gmf.py","tools/ppc_harness.py",
             "tools/texture_oracle.py","port/level_art.cpp","port/level_art.h","port/gmf_textures.cpp","port/core_host.cpp"]
    assets=["GFX/FE/LEVEL.gmf","GFX/FE/level_art.bin","GFX/FE/BG1.gmf","GFX/SFX/FONT.gmf"]
    report={"status":"passed",**trace_report,"executable_sha256":sha,
            "source_sha256":{p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in sources},
            "assets":{p:hashlib.sha256((root/p).read_bytes()).hexdigest() for p in assets},
            "pixels_compared":pixels,"textures":checked,"cards_rendered":13,"cards":cards,
            "malformed_assets_rejected":malformed,"invalid_level_indices_rejected":3,"oracle":oracle_report,
            "scope":"Original bounded GDS export identity and 73 native texture pixel comparisons against unchanged Dolphin decoder, including original paired IA8 palettes. Thirteen static PC card compositions, not original GPU/camera/carousel equivalence."}
    output.write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
    print(f"Level art passed: {nt} textures, {pixels:,} pixels, {ng} meshes, 200 triangles, 13 cards, {len(malformed)} malformed assets")


if __name__=="__main__":main()
