"""Differentially verify the transformed-corner clip predicate."""
import hashlib,itertools,json,math,random,struct
from pathlib import Path
from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0,UC_PPC_REG_1,UC_PPC_REG_3,UC_PPC_REG_4,UC_PPC_REG_5,UC_PPC_REG_6,UC_PPC_REG_7,UC_PPC_REG_14,UC_PPC_REG_31,UC_PPC_REG_LR,UC_PPC_REG_MSR,UC_PPC_REG_PC)
from dol import Dol
from ppc_harness import ROOT,STOP,STACK,PowerPCMachine,compile_cpp,load_default_tools
NAME="func_800BC4E4";START=0x800BC4E4
RECORD,ACTOR=0x81300000,0x81400000
CALLS,REJECTS=0x80189C10,0x80189C0C
AXIS_X,AXIS_Y,AXIS_Z=0x801F9400,0x801F9418,0x801F9430
MATRIX,CLIP_MIN,CLIP_MAX,CORNER,THRESHOLD=0x801F93A0,0x801F92CC,0x801F92DC,0x801F92BC,0x800F86C8
REPORT=ROOT/"build/research/renderer-clip-test-verification.json"
SOURCE=ROOT/"research/renderer_clip_test_candidates.cpp";LINKER=ROOT/"research/renderer_clip_test_candidates.ld"
TRANSFORM_SOURCE=ROOT/"research/renderer_transform_candidates.cpp"
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def f32(x):return struct.unpack(">f",struct.pack(">f",x))[0]
def bits(values):return b"".join(struct.pack(">f",x) for x in values)
def setup(machine,case,seed):
 c=machine.cpu;rng=random.Random(seed)
 for i in range(32):c.reg_write(UC_PPC_REG_0+i,rng.getrandbits(32))
 c.reg_write(UC_PPC_REG_1,STACK);c.reg_write(UC_PPC_REG_LR,STOP);c.reg_write(UC_PPC_REG_MSR,0x2000);c.reg_write(UC_PPC_REG_3,RECORD)
 center,extent,bounds,clip_min,clip_max,matrix,flags,threshold,call_count,reject_count=case
 c.mem_write(RECORD,bytes(0x100));c.mem_write(RECORD,struct.pack(">I",ACTOR));c.mem_write(RECORD+0x10,bits(bounds))
 c.mem_write(ACTOR,bytes(0x40));c.mem_write(ACTOR,bits(center[:3]+[0.0]+extent))
 c.mem_write(CALLS,struct.pack(">I",call_count));c.mem_write(REJECTS,struct.pack(">I",reject_count))
 c.mem_write(CLIP_MIN,bits(clip_min));c.mem_write(CLIP_MAX,bits(clip_max));c.mem_write(MATRIX,bits(matrix));c.mem_write(THRESHOLD,bits([threshold]))
 c.mem_write(AXIS_X,struct.pack(">4I",*flags[0]));c.mem_write(AXIS_Y,struct.pack(">4I",*flags[1]));c.mem_write(AXIS_Z,struct.pack(">4I",*flags[2]))
def run(machine,original):
 c=machine.cpu;trace=[]
 def matrix_vector(uc,address,size,data):
  def floats(ptr,n):return tuple(struct.unpack(">f",uc.mem_read(ptr+4*i,4))[0] for i in range(n))
  trace.append((uc.reg_read(UC_PPC_REG_3),floats(uc.reg_read(UC_PPC_REG_4),16),floats(uc.reg_read(UC_PPC_REG_5),4)))
 h=c.hook_add(UC_HOOK_CODE,matrix_vector,begin=0x800B6E14,end=0x800B6E14)
 c.ctl_flush_tb();c.emu_start(START if original else machine.symbols[NAME],STOP,count=30000)
 if c.reg_read(UC_PPC_REG_PC)!=STOP:raise AssertionError(f"clip predicate stopped at {c.reg_read(UC_PPC_REG_PC):#x}")
 result=(c.reg_read(UC_PPC_REG_3),tuple(trace),bytes(c.mem_read(CALLS,4)),bytes(c.mem_read(REJECTS,4)),bytes(c.mem_read(CORNER,12)),bytes(c.mem_read(CLIP_MIN,12)),bytes(c.mem_read(CLIP_MAX,12)),bytes(c.mem_read(0x801F930C,12)),bytes(c.mem_read(0x801F931C,16)),tuple(c.reg_read(UC_PPC_REG_0+i) for i in range(14,32)),c.reg_read(UC_PPC_REG_1))
 c.hook_del(h)
 return result
def main():
 REPORT.parent.mkdir(parents=True,exist_ok=True);REPORT.write_text('{"status":"not_verified"}\n')
 dol=Dol(ROOT/"baserom.dol");zig,link=load_default_tools();elf,commands=compile_cpp(zig,link,"renderer_clip_test_candidates",extra_sources=(TRANSFORM_SOURCE,))
 old=PowerPCMachine(dol,{"original":(START,None)});new=PowerPCMachine(dol,{NAME:(0,"gpr")},elf=elf)
 cases=[]
 # Directed data covers each axis choice and threshold edge before the randomized sweep.
 for i in range(64):
  flags=tuple(tuple((i>>(axis*4+j))&1 for j in range(4)) for axis in range(3))
  corners=[(-2.0,3.0,-4.0),(5.0,-6.0,7.0),(-8.0,9.0,-10.0)]
  clip_min=[v-0.25 for v in corners[0]];clip_max=[v+0.25 for v in corners[0]]
  center=[i*.125-4,1.25,-2.5,0.0];extent=[.5,1.5,2.5];bounds=[-1.,1.,-2.,2.,-3.,3.]
  matrix=[((j+1)*(i+3)%17-8)*.125 for j in range(16)];threshold=f32((i%9-4)*.5)
  cases.append((center,extent,bounds,clip_min,clip_max,matrix,flags,threshold,i*3,100-i))
 rng=random.Random(0xBC4E4)
 for i in range(512):
  randf=lambda: f32(rng.uniform(-20.0,20.0))
  flags=tuple(tuple(rng.randrange(2) for _ in range(4)) for _ in range(3))
  case=([randf() for _ in range(3)]+[0.0],[abs(randf()) for _ in range(3)],[randf() for _ in range(6)],[randf() for _ in range(3)],[randf() for _ in range(3)],[randf() for _ in range(16)],flags,randf(),rng.getrandbits(32),rng.getrandbits(32))
  cases.append(case)
 rejected=0;transformed=0
 for i,case in enumerate(cases):
  for m in (old,new):setup(m,case,0xBC4E4+i)
  a=run(old,True);b=run(new,False)
  if a!=b:raise AssertionError({"case":i,"inputs":case,"original_return":a[0],"candidate_return":b[0],"original_matrix_calls":a[1],"candidate_matrix_calls":b[1],"original_corner":a[4].hex(),"candidate_corner":b[4].hex()})
  rejected+=a[0];transformed+=len(a[1])
 report={"status":"passed","dol_sha1":dol.sha1,"calls_compared":{NAME:len(cases)},"per_function_addresses":{NAME:START},
  "scope":f"Complete 424-byte clipping routine compared in {len(cases)} pristine-DOL cases with the readable 556-byte func_800BCB68 composed in the candidate. Compared all {transformed} func_800B6E14 call traces and matrix/vector arguments, return, clip counters/corner, min/max bounds, transformed XYZ scratch, transformed result vector, callee-saved GPRs and stack. The caller's uninitialized fourth input word copied into transform scratch is excluded; the helper's homogeneous W used for transforms is fixed at 1 in both runs. func_800B6E14 executed from the DOL in both runs.",
  "dependencies":["func_800B6E14 matrix-vector multiply; executed identically from pristine DOL"],"elf_path":str(elf.relative_to(ROOT)),"elf_sha256":sha(elf),
  "source_sha256":{"baserom.dol":sha(ROOT/"baserom.dol"),str(SOURCE.relative_to(ROOT)):sha(SOURCE),str(TRANSFORM_SOURCE.relative_to(ROOT)):sha(TRANSFORM_SOURCE),str(LINKER.relative_to(ROOT)):sha(LINKER),str(Path(__file__).relative_to(ROOT)):sha(Path(__file__))},"compile_commands":commands}
 REPORT.write_text(json.dumps(report,indent=2)+"\n");print(json.dumps({"status":"passed","cases":len(cases),"rejected":rejected,"transform_calls":transformed,"report":str(REPORT)},indent=2))
if __name__=="__main__":main()
