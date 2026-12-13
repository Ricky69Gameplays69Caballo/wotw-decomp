"""Verify the render-list routine composed with its recovered clip predicate."""
import hashlib,itertools,json,random,struct
from pathlib import Path
from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0,UC_PPC_REG_1,UC_PPC_REG_3,UC_PPC_REG_4,UC_PPC_REG_5,UC_PPC_REG_6,UC_PPC_REG_7,UC_PPC_REG_14,UC_PPC_REG_LR,UC_PPC_REG_MSR,UC_PPC_REG_PC)
from dol import Dol
from ppc_harness import ROOT,STOP,STACK,PowerPCMachine,compile_cpp,load_default_tools
NAME="PSR_ClipAndAddObjectToRenderList";START=0x800B8B68;MATRIX_VECTOR=0x800B6E14
RECORD,ACTOR,CHILD=0x81300000,0x81400000,0x81410000
ENABLED,PARENT,COUNTS=0x801887F8,0x80188730,0x80188810
CALLS,REJECTS=0x80189C10,0x80189C0C
AXIS_X,AXIS_Y,AXIS_Z=0x801F9400,0x801F9418,0x801F9430
MATRIX,CLIP_MIN,CLIP_MAX,CORNER,THRESHOLD=0x801F93A0,0x801F92CC,0x801F92DC,0x801F92BC,0x800F86C8
ARRAYS=(0x81500000,0x81508000,0x81510000,0x81518000,0x81520000);ARRAY_BYTES=0x6000
REPORT=ROOT/"build/research/renderer-clip-add-verification.json"
SOURCE=ROOT/"research/renderer_clip_add_candidates.cpp"
CLIP_SOURCE=ROOT/"research/renderer_clip_test_candidates.cpp"
TRANSFORM_SOURCE=ROOT/"research/renderer_transform_candidates.cpp"
LINKER=ROOT/"research/renderer_clip_add_candidates.ld"
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def bits(values):return b"".join(struct.pack(">f",x) for x in values)
def setup(machine,scenario,seed):
 enabled,child_ptr,child_flags,actor_flags,record_flags,record_byte,count,mode,clip_case=scenario
 c=machine.cpu;rng=random.Random(seed)
 for i in range(32):c.reg_write(UC_PPC_REG_0+i,rng.getrandbits(32))
 c.reg_write(UC_PPC_REG_1,STACK);c.reg_write(UC_PPC_REG_LR,STOP);c.reg_write(UC_PPC_REG_MSR,0x2000)
 c.reg_write(UC_PPC_REG_3,mode);c.reg_write(UC_PPC_REG_4,RECORD)
 c.mem_write(ENABLED,struct.pack(">I",enabled));c.mem_write(PARENT,struct.pack(">I",0x81234567))
 c.mem_write(COUNTS,struct.pack(">6I",*([count]*6)))
 for off,ptr in zip((0x1c,0x20,0x24,0x28),(ARRAYS[0],ARRAYS[1],ARRAYS[2],ARRAYS[3])):c.mem_write(0x80188810+off,struct.pack(">I",ptr))
 c.mem_write(0x801F7BCC,struct.pack(">I",ARRAYS[4]))
 c.mem_write(RECORD,bytes(0x200));c.mem_write(RECORD,struct.pack(">I",ACTOR));c.mem_write(RECORD+0x0c,struct.pack(">I",record_flags));c.mem_write(RECORD+0x90,bytes([record_byte]));c.mem_write(RECORD+0x94,struct.pack(">I",child_ptr));c.mem_write(RECORD+0x98,struct.pack(">I",0xaabbccdd))
 center=[rng.uniform(-8,8) for _ in range(3)];extent=[rng.uniform(0,4) for _ in range(3)]
 c.mem_write(ACTOR,bytes(0x100));c.mem_write(ACTOR,bits(center+[0.0]+extent));c.mem_write(RECORD+0x10,bits([rng.uniform(-4,4) for _ in range(16)]))
 c.mem_write(CHILD,bytes(0x200));c.mem_write(CHILD+0xea,struct.pack(">H",child_flags))
 for ptr in ARRAYS:c.mem_write(ptr,bytes((seed*13+j*3+7)&0xff for j in range(ARRAY_BYTES)))
 # Keep corner endpoints identical while varying all four plane equations.
 corner=[1.25,-2.5,3.75]
 c.mem_write(CLIP_MIN,bits(corner));c.mem_write(CLIP_MAX,bits(corner))
 if clip_case==0: translations=[-1.0,-1.0,-1.0,-1.0]
 elif clip_case==1: translations=[1.0,1.0,1.0,1.0]
 elif clip_case==2: translations=[0.0,0.0,0.0,0.0]
 else: translations=[rng.uniform(-2,2) for _ in range(4)]
 matrix=[]
 for i in range(4):matrix.extend([rng.uniform(-1,1),rng.uniform(-1,1),rng.uniform(-1,1),translations[i]])
 c.mem_write(MATRIX,bits(matrix));c.mem_write(THRESHOLD,bits([0.0]))
 flags=tuple(tuple(rng.randrange(2) for _ in range(4)) for _ in range(3))
 for ptr,axis in zip((AXIS_X,AXIS_Y,AXIS_Z),flags):c.mem_write(ptr,struct.pack(">4I",*axis))
 c.mem_write(CALLS,struct.pack(">I",seed*7));c.mem_write(REJECTS,struct.pack(">I",seed*3))
def run(machine,original):
 c=machine.cpu;trace=[]
 def matrix_vector(uc,address,size,data):
  def floats(ptr,n):return tuple(struct.unpack(">f",uc.mem_read(ptr+4*i,4))[0] for i in range(n))
  trace.append((uc.reg_read(UC_PPC_REG_3),floats(uc.reg_read(UC_PPC_REG_4),16),floats(uc.reg_read(UC_PPC_REG_5),4)))
 h=c.hook_add(UC_HOOK_CODE,matrix_vector,begin=MATRIX_VECTOR,end=MATRIX_VECTOR);c.ctl_flush_tb()
 c.emu_start(START if original else machine.symbols[NAME],STOP,count=30000)
 if c.reg_read(UC_PPC_REG_PC)!=STOP:raise AssertionError(f"{NAME} stopped at {c.reg_read(UC_PPC_REG_PC):#x}")
 result=(c.reg_read(UC_PPC_REG_3),tuple(trace),bytes(c.mem_read(COUNTS,0x2c)),bytes(c.mem_read(RECORD+0x98,4)),tuple(bytes(c.mem_read(ptr,ARRAY_BYTES)) for ptr in ARRAYS),bytes(c.mem_read(CALLS,4)),bytes(c.mem_read(REJECTS,4)),bytes(c.mem_read(CORNER,12)),bytes(c.mem_read(CLIP_MIN,12)),bytes(c.mem_read(CLIP_MAX,12)),bytes(c.mem_read(0x801F930C,12)),bytes(c.mem_read(0x801F931C,16)),tuple(c.reg_read(UC_PPC_REG_0+i) for i in range(14,32)),c.reg_read(UC_PPC_REG_1))
 c.hook_del(h);return result
def main():
 REPORT.parent.mkdir(parents=True,exist_ok=True);REPORT.write_text('{"status":"not_verified"}\\n')
 dol=Dol(ROOT/"baserom.dol");zig,link=load_default_tools()
 elf,commands=compile_cpp(zig,link,"renderer_clip_add_candidates",extra_sources=(CLIP_SOURCE,TRANSFORM_SOURCE))
 old=PowerPCMachine(dol,{"original":(START,None)});new=PowerPCMachine(dol,{NAME:(0,"gpr")},elf=elf)
 cases=0;matrix_calls=0;product=itertools.product((0,1),(0,CHILD),(0,0x20),(0,1,2,3,4,255),(0,0x08000000),(0,1,255),(0,1,2999,3000,3001))
 for values in product:
  enabled,child_ptr,child_flags,actor_flags,record_flags,record_byte,count=values
  mode=(0,1,0xffffffff)[(cases//3)%3];clip_case=cases%4;scenario=(*values,mode,clip_case)
  for m in (old,new):setup(m,scenario,cases+1)
  a=run(old,True);b=run(new,False)
  if a!=b:raise AssertionError({"case":cases,"scenario":scenario,"original_return":a[0],"candidate_return":b[0],"original_matrix_calls":a[1],"candidate_matrix_calls":b[1],"counter_match":(a[5:7]==b[5:7]),"corner":(a[7].hex(),b[7].hex()),"queue_counts":(a[2].hex(),b[2].hex()),"callee_saved":a[12]==b[12],"stack":(a[13],b[13])})
  matrix_calls+=len(a[1])
  cases+=1
 report={"status":"passed","dol_sha1":dol.sha1,"calls_compared":{NAME:cases},"per_function_addresses":{NAME:START},
  "scope":f"Complete 460-byte render-list routine compared in {cases} pristine-DOL scenarios with readable 424-byte func_800BC4E4 and 556-byte func_800BCB68 composed in the candidate. All {matrix_calls} func_800B6E14 matrix/vector calls executed from the DOL and their matrix/vector values were compared. Compared return, queue counters/arrays, parent pointer, clip counters/corner, bounds outputs, transformed scratch vectors and ABI state. The fourth input-corner scratch word is excluded because the DOL caller leaves that stack word uninitialized and the candidate uses a different stack frame.",
  "dependencies":["func_800B6E14 matrix-vector multiply; executed identically from pristine DOL"],"elf_path":str(elf.relative_to(ROOT)),"elf_sha256":sha(elf),
  "source_sha256":{"baserom.dol":sha(ROOT/"baserom.dol"),str(SOURCE.relative_to(ROOT)):sha(SOURCE),str(CLIP_SOURCE.relative_to(ROOT)):sha(CLIP_SOURCE),str(TRANSFORM_SOURCE.relative_to(ROOT)):sha(TRANSFORM_SOURCE),str(LINKER.relative_to(ROOT)):sha(LINKER),str(Path(__file__).relative_to(ROOT)):sha(Path(__file__))},"compile_commands":commands}
 REPORT.write_text(json.dumps(report,indent=2)+"\n");print(json.dumps({"status":"passed","cases":cases,"routine":NAME,"report":str(REPORT)},indent=2))
if __name__=="__main__":main()
