"""Differentially verify the Beach special-event curve selector."""
import hashlib,json,os,struct,subprocess
from pathlib import Path
from dol import Dol
from ppc_harness import ROOT,PowerPCMachine,load_default_tools,STACK
from unicorn.ppc_const import UC_PPC_REG_1
FUNCTION="func_80068444";ADDRESS=0x80068444;SELF=0x80150000
REPORT=ROOT/"build/research/beach-event-curve-verification.json"
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def build():
 z,l=load_default_tools();out=ROOT/"build/research";out.mkdir(parents=True,exist_ok=True);src=ROOT/"research/beach_event_candidates.cpp";obj=out/"beach_event_candidates.o";elf=out/"beach_event_candidates.elf";lds=out/"beach_event_candidates.ld"
 lds.write_text("SECTIONS { . = 0x81400000; .text : { *(.text*) } .rodata : { *(.rodata*) } .data : { *(.data*) } .bss : { *(.bss*) *(COMMON) } }\n",encoding="utf-8")
 env=os.environ.copy()
 for k,leaf in (("ZIG_GLOBAL_CACHE_DIR","beach-event-zig-global"),("ZIG_LOCAL_CACHE_DIR","beach-event-zig-local")):
  q=ROOT/"build"/leaf;q.mkdir(parents=True,exist_ok=True);env[k]=str(q)
 cc=[str(z),"c++","-target","powerpc-freestanding-none","-O2","-ffreestanding","-fno-exceptions","-fno-rtti","-fno-stack-protector","-ffp-contract=off","-fno-vectorize","-fno-slp-vectorize","-fno-pic","-nostdlib","-I",str(ROOT),"-I",str(ROOT/"include"),"-c",str(src),"-o",str(obj)]
 link=[str(l),"-m","elf32ppc","-T",str(lds),str(obj),"-o",str(elf)];subprocess.run(cc,cwd=ROOT,env=env,check=True);subprocess.run(link,cwd=ROOT,check=True)
 versions={"zig":subprocess.run([str(z),"version"],capture_output=True,text=True,check=True).stdout.strip(),"linker":subprocess.run([str(l),"--version"],capture_output=True,text=True,check=True).stdout.splitlines()[0]}
 return src,obj,elf,lds,cc,link,versions
def main():
 REPORT.parent.mkdir(parents=True,exist_ok=True);REPORT.write_text('{"status":"not_verified"}\n',encoding="utf-8")
 src,obj,elf,lds,cc,link,versions=build();dp=ROOT/"baserom.dol";dol=Dol(dp);original=PowerPCMachine(dol,{FUNCTION:(ADDRESS,None)});candidate=PowerPCMachine(dol,{FUNCTION:(ADDRESS,None)},elf=elf)
 cases=[];scenarios=[]
 scenarios.extend((0,i) for i in range(360));scenarios.extend((1,i) for i in range(540));scenarios.extend((2,i) for i in range(240));scenarios.extend((3,i) for i in range(72));scenarios.extend((4,i) for i in range(1000));scenarios.extend((5,i) for i in range(360));scenarios.extend((6,i) for i in (0,1,179,180,0xFFFFFFFF));scenarios.extend((255,i) for i in (0,1,0xFFFFFFFF))
 for state,frame in scenarios:
  initial=bytearray([0xA5])*0x4700;initial[0x4668]=state;struct.pack_into(">I",initial,0x3F28,frame)
  original.cpu.mem_write(SELF,bytes(initial));candidate.cpu.mem_write(SELF,bytes(initial))
  original.call(FUNCTION,SELF);candidate.call(FUNCTION,SELF)
  if original.cpu.reg_read(UC_PPC_REG_1)!=STACK or candidate.cpu.reg_read(UC_PPC_REG_1)!=STACK:raise AssertionError("stack pointer not restored")
  old=bytes(original.cpu.mem_read(SELF,len(initial)));new=bytes(candidate.cpu.mem_read(SELF,len(initial)))
  if old!=new:
   off=next(i for i,(a,b) in enumerate(zip(old,new)) if a!=b)
   raise AssertionError(f"memory mismatch state={state}, frame={frame}, first_offset={off:#x}, DOL={old[off:off+8].hex()}, candidate={new[off:off+8].hex()}")
  cases.append({"state":state,"frame":frame,"output_3f34":old[0x3F34:0x3F38].hex(),"output_4664":old[0x4664:0x4668].hex()})
 report={"status":"passed","dol_sha1":dol.sha1,"source_sha256":{"baserom.dol":sha(dp),"research/beach_event_candidates.cpp":sha(src),"asm/SpecialEvents/SE_Beach.s":sha(ROOT/"asm/SpecialEvents/SE_Beach.s"),"tools/verify_beach_event_curve.py":sha(Path(__file__)),"build/research/beach_event_candidates.ld":sha(lds)},"elf_path":"build/research/beach_event_candidates.elf","elf_sha256":sha(elf),"object_path":"build/research/beach_event_candidates.o","object_sha256":sha(obj),"per_function":{FUNCTION:len(cases)},"per_function_addresses":{FUNCTION:ADDRESS},"cases":cases,"compile_command":cc,"link_command":link,"tool_versions":versions,"scope":"State-selected Beach special-event float curves and exact writes to event offsets +0x3F34/+0x4664; six valid state branches are exhaustively checked over supported table-index intervals, plus invalid-state no-op cases. Original DOL lookup table and constants are executed in both runs. No dependencies are stubbed."}
 REPORT.write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8");print(json.dumps({"status":"passed","cases":len(cases),"report":str(REPORT)},indent=2))
if __name__=="__main__":main()
