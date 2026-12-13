"""Compare native idle motion with original animation, timing and skinning code."""
import argparse
import hashlib
import json
import math
import struct
import tempfile
from pathlib import Path
from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import UC_PPC_REG_31,UC_PPC_REG_8,UC_PPC_REG_FPR0,UC_PPC_REG_PC
from export_characters import character_bytes,idle_bytes,CHARACTERS
from trace_character_skin import original_skin
from trace_gmf import OBJECT
from ppc_harness import ROOT,STOP,begin_report
from native_pc import validate_native_build
from verify_textures import run,read_png

def verify_original_clock(snapshot,frames):
    cpu=snapshot["cpu"];player=0x81340000
    # Execute the loop boundary in CPlayerAnim::Process, with idle state 9
    # and the original 30/60 advance. Stop before unrelated state changes.
    stopped=[]
    def hook(uc,address,size,user):
        stopped.append(address);cpu.emu_stop()
    handles=[cpu.hook_add(UC_HOOK_CODE,hook,begin=a,end=a) for a in (0x8003a39c,0x8003a488)]
    try:
        value=0.0;sequence=[]
        for step in range((frames*2-1)*3):
            value+=.5;cpu.mem_write(player+0x7dec,struct.pack(">f",value));cpu.mem_write(player+0x7dfa,struct.pack(">H",frames))
            cpu.mem_write(player+0x7e04,bytes((9,)));cpu.mem_write(player+0x7dfc,bytes(4))
            cpu.mem_write(player+0x834,struct.pack(">I",0x81380000))
            cpu.reg_write(UC_PPC_REG_31,player)
            cpu.reg_write(UC_PPC_REG_8,0)
            cpu.reg_write(UC_PPC_REG_FPR0+31,struct.unpack(">Q",struct.pack(">d",.5))[0])
            cpu.emu_start(0x8003a2f8,STOP,count=300)
            if cpu.reg_read(UC_PPC_REG_PC) not in (0x8003a39c,0x8003a488):raise AssertionError("Original idle loop boundary did not finish")
            value=struct.unpack(">f",cpu.mem_read(player+0x7dec,4))[0];sequence.append(value)
            if value!=((step+1)%(frames*2-1))*.5:raise AssertionError(f"Idle loop step {step}: original {value}, expected {((step+1)%(frames*2-1))*.5}, stopped {cpu.reg_read(UC_PPC_REG_PC):#x}")
        return len(sequence)
    finally:
        for handle in handles:cpu.hook_del(handle)

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--native-exe",type=Path,required=True);args=parser.parse_args()
    report_path=ROOT/"build/pc/idle-animation-verification.json";begin_report(report_path)
    native,_,sha=validate_native_build(args.native_exe);root=ROOT/"game/assets/files";reports={};total=0;max_error=0
    with tempfile.TemporaryDirectory(prefix="wotw-idle-check-") as folder:
        temp=Path(folder)
        for character,relative in enumerate(CHARACTERS):
            path=root/"GFX/CAST"/relative;loaded={};model,metadata=character_bytes(path,idle_dump=loaded)
            motion,idle=idle_bytes(path,model,loaded);snapshot=loaded["snapshot"];cpu=snapshot["cpu"];machine=snapshot["machine"]
            dol=machine.cpu;state=bytes(cpu.mem_read(0x8017d03c+9*14,14))
            if state[8]!=9 or state[9]!=12:raise AssertionError("Original default idle animation binding changed")
            if struct.unpack(">f",cpu.mem_read(0x800f3fa8,4))[0]!=30:raise AssertionError("Original animation clock changed")
            clock_steps=verify_original_clock(snapshot,idle["source_frames"])
            duration=idle["duration_seconds"]
            times=[0,1/120,1/60,3/60,.15,duration-1/60,duration,duration+.15,14.95,1000000.125]
            cases=[];ground=struct.unpack(">f",struct.pack(">f",metadata["bounds"][1]))[0]
            for seconds in times:
                sample=int(math.floor((seconds*60)%idle["samples"]));frame=sample*.5
                cpu.mem_write(0x81205000,struct.pack(">fhhf",frame,-1,0,0));machine.call("frame",0x81204000,OBJECT,loaded["animation_index"],0x81205000)
                machine.call("joints",0x81208000,OBJECT,0x81204000,0,instruction_budget=1000000)
                arrays={}
                for array,_,_ in loaded["skin_keys"]:
                    if array not in arrays:
                        entries=struct.unpack(">H",cpu.mem_read(array+2,2))[0]
                        arrays[array]=original_skin(snapshot,array,3,entries,1/(2048 if character else 1024))
                pose=temp/"pose.bin";run(native,"--export-character-pose",root,f"{character},{seconds:.17g}",pose);data=pose.read_bytes()
                if data[:4]!=b"WCP1" or struct.unpack_from("<I",data,4)[0]!=len(loaded["vertex_indices"]) or len(data)!=8+len(loaded["vertex_indices"])*12:raise AssertionError("Native pose export shape differs")
                error=0
                for i,vertex in enumerate(loaded["vertex_indices"]):
                    array,index,_=loaded["skin_keys"][vertex];x,y,z=arrays[array][index]
                    expected=((77 if character else 45)+(x+z)*math.sqrt(.5),y-ground,(112 if character else 100)+(z-x)*math.sqrt(.5))
                    actual=struct.unpack_from("<3f",data,8+i*12)
                    error=max(error,max(abs(actual[k]-expected[k]) for k in range(3)))
                if error>.00003:raise AssertionError(f"Native {relative} idle at {seconds}s differs from original skinning by {error}")
                max_error=max(max_error,error);total+=len(loaded["skin_sources"])
                cases.append({"seconds":seconds,"sample":sample,"frame":frame,"max_position_error":error})
            png=ROOT/"build/research"/("tom-idle-middle.png" if not character else "jerry-idle-middle.png")
            run(native,"--export-character-model",root,f"{character},0.15",png)
            _,_,middle=read_png(png);start=ROOT/"build/research"/("tom-model.png" if not character else "jerry-model.png")
            run(native,"--export-character-model",root,character,start);_,_,initial=read_png(start)
            if initial==middle:raise AssertionError("Idle pose does not visibly change")
            reports[path.stem]={**idle,"animation_index":loaded["animation_index"],"original_clock_steps":clock_steps,"cases":cases}
        benchmark=run(native,"--character-idle-test",root)
        if "long-run wrap passed" not in benchmark:raise AssertionError("Native idle clock/camera checks incomplete")
    sources=["tools/verify_idle_animation.py","tools/export_characters.py","tools/trace_character_skin.py","tools/trace_gmf.py","tools/gmf_scene.py","port/kitchen_map.cpp","port/kitchen_map.h","port/texture_window.cpp","port/gmf_textures.h","port/frontend.cpp","port/quick_screen.cpp"]
    assets=["GFX/CAST/"+str(Path(relative).with_suffix(suffix)).replace("\\","/") for relative in CHARACTERS for suffix in (".GCD",".wcm",".wca")]
    report={"status":"passed","dol_sha1":metadata["dol_sha1"],"executable_sha256":sha,"characters":reports,"pose_cases":20,
            "skin_vertices_compared":total,"max_position_error":max_error,"benchmark":benchmark.strip(),
            "source_sha256":{p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in sources},
            "assets":{p:hashlib.sha256((root/p).read_bytes()).hexdigest() for p in assets},
            "scope":"Original normal standing idle ID12, original loop clock, 60 Hz original joint samples and native weighted mesh playback at fixed spawn positions with approximate lighting. Other body clips and player locomotion have separate reports; this suite does not verify facial morphs, full player physics or combat."}
    report_path.write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
    print(f"Idle animation passed: 20 timed poses, {total:,} original skinned vertices, max error {max_error:.8f}; {benchmark.strip()}")

if __name__=="__main__":main()
