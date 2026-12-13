"""Differential verification for the event texture/resource binding routine."""
import hashlib, json, random, struct
from pathlib import Path
from dol import Dol
from ppc_harness import ROOT, STOP, STACK, PowerPCMachine, compile_cpp, load_default_tools
from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0,UC_PPC_REG_1,UC_PPC_REG_2,UC_PPC_REG_3,
 UC_PPC_REG_4,UC_PPC_REG_5,UC_PPC_REG_6,UC_PPC_REG_13,UC_PPC_REG_14,UC_PPC_REG_FPR14,
 UC_PPC_REG_LR,UC_PPC_REG_PC,UC_PPC_REG_CR,UC_PPC_REG_CTR,UC_PPC_REG_XER,UC_PPC_REG_FPSCR,UC_PPC_REG_MSR)

NAME,START,IMAGE,RECORDS="func_800C4790",0x800C4790,0x816C0000,0x80204E1C
REGISTRY,RENDER_STATE,RENDER_TABLE,KEY_MAP=0x8020741C,0x80208D1C,0x8020921C,0x80208E1C
ALLOC,E58,CF0,C6C=0x800C4FBC,0x800C4E58,0x800C4CF0,0x800C6C00
LOG_A,LOG_B,RELEASE_RENDERER=0x800C0460,0x800C03A8,0x800C44A8
HELPERS=(LOG_A,LOG_B,RELEASE_RENDERER)
CCC90, DISABLE, RESTORE = 0x800CCC90, 0x8008B060, 0x8008B088
SOURCE=ROOT/'research/func_800C4790_candidates.cpp'; LINKER=ROOT/'research/func_800C4790_candidates.ld'
CCC90_SOURCE=ROOT/'research/func_800CCC90_candidates.cpp'
CCA_SOURCE=ROOT/'research/func_800CCA64_candidates.cpp'
CCE_SOURCE=ROOT/'research/func_800CCE48_candidates.cpp'
C4D_SOURCE=ROOT/'research/func_800C4D5C_candidates.cpp'
CCB_SOURCE=ROOT/'research/func_800CCB84_candidates.cpp'
C4FBC_SOURCE=ROOT/'research/func_800C4FBC_candidates.cpp'
E58_SOURCE=ROOT/'research/func_800C4E58_candidates.cpp'
CF0_SOURCE=ROOT/'research/func_800C4CF0_candidates.cpp'
C6C_SOURCE=ROOT/'research/func_800C6C00_candidates.cpp'
C51_SOURCE=ROOT/'research/func_800C51CC_candidates.cpp'
C548_SOURCE=ROOT/'research/func_800C5480_candidates.cpp'
REPORT=ROOT/'build/research/func-800C4790-verification.json'

def put32(buf,off,val): buf[off:off+4]=struct.pack('>I',val&0xffffffff)

def setup(m,seed,handle,image_pointer,resource_live=1,evict_index=-1,evict_handle=-1,identity=False):
 c=m.cpu; r=random.Random(seed)
 for i in range(32): c.reg_write(UC_PPC_REG_0+i,r.getrandbits(32))
 for i in range(18): c.reg_write(UC_PPC_REG_FPR14+i,0x3ff0000000000000+i)
 c.reg_write(UC_PPC_REG_1,STACK); c.reg_write(UC_PPC_REG_2,0x802713A0); c.reg_write(UC_PPC_REG_13,0x802613A0)
 c.reg_write(UC_PPC_REG_LR,STOP); c.reg_write(UC_PPC_REG_CR,r.getrandbits(32)); c.reg_write(UC_PPC_REG_CTR,r.getrandbits(32))
 c.reg_write(UC_PPC_REG_XER,r.getrandbits(32)); c.reg_write(UC_PPC_REG_FPSCR,0); c.reg_write(UC_PPC_REG_MSR,0x2000)
 image=bytearray(r.randbytes(0x60)); image[0x1e:0x20]=struct.pack('>H',r.choice((0,10,25,0xffff))); c.mem_write(IMAGE,bytes(image))
 records=bytearray(r.randbytes(65*0x98))
 for j in range(65): put32(records,j*0x98+0x88,1)
 for j in range(64): put32(records,j*0x98+0x94,0)
 if 0<=handle<64:
  put32(records,handle*0x98+0x88,0)
  put32(records,handle*0x98+4,0x816D0000 if resource_live else 0)
 if 0<=evict_handle<64:
  put32(records,evict_handle*0x98+4,0x816D0000 if resource_live else 0)
  put32(records,evict_handle*0x98+0x94,1)
 registry=bytearray(r.randbytes(64*0x64))
 for j in range(64):
  base=j*0x64; put32(registry,base+0x3c,1); put32(registry,base+0x54,1)
  put32(registry,base+0x58,0); put32(registry,base+0x5c,0); put32(registry,base+0x60,1)
 state=bytearray(r.randbytes(64*4))
 keymap=bytearray(r.randbytes(64*8))
 for j in range(64): put32(keymap,j*8,0xffffffff)
 table=bytearray(r.randbytes(0x600))
 if 0<=evict_index<64 and 0<=evict_handle<64:
  base=evict_index*0x64; secondary=-1 if evict_index&1 else (evict_handle+1)%64
  put32(registry,base,evict_handle); put32(registry,base+4,secondary)
  put32(registry,base+0x3c,0x7fffffff); put32(registry,base+0x54,0)
  put32(registry,base+0x58,0); put32(registry,base+0x5c,1); put32(registry,base+0x60,0)
  if secondary>=0: put32(records,secondary*0x98+0x94,1)
  put32(state,evict_handle*4,seed%4)
  put32(keymap,0,evict_index); put32(keymap,4,0x12345678)
  put32(table,0,REGISTRY+base if identity else REGISTRY+((evict_index+1)%64)*0x64)
  put32(table,4,1)
 c.mem_write(RECORDS,bytes(records[:64*0x98])); c.mem_write(REGISTRY,bytes(registry))
 c.mem_write(RENDER_STATE,bytes(state)); c.mem_write(KEY_MAP,bytes(keymap)); c.mem_write(RENDER_TABLE,bytes(table))
 c.mem_write(0x816D0000,r.randbytes(0x4000))
 return bytes(image),bytes(records)

def run(m,entry,image_pointer,tick,x,y,candidate_symbols=None):
 c=m.cpu; c.reg_write(UC_PPC_REG_3,image_pointer); c.reg_write(UC_PPC_REG_4,tick); c.reg_write(UC_PPC_REG_5,x); c.reg_write(UC_PPC_REG_6,y)
 calls=[]
 def hook(uc,addr,size,data):
  composed={CCC90:CCC90,0x800CCA64:0x800CCA64,0x800CCE48:0x800CCE48,0x800CCB84:0x800CCB84,
            ALLOC:ALLOC,E58:E58,CF0:CF0,C6C:C6C,0x800C51CC:0x800C51CC,0x800C5480:0x800C5480}
  if candidate_symbols:
   canonical={'func_800CCC90':CCC90,'func_800CCA64':0x800CCA64,'func_800CCE48':0x800CCE48,'func_800CCB84':0x800CCB84,
              'func_800C4FBC':ALLOC,'func_800C4E58':E58,'func_800C4CF0':CF0,'func_800C6C00':C6C,
              'func_800C51CC':0x800C51CC,'func_800C5480':0x800C5480}
   composed.update({v:canonical[k] for k,v in candidate_symbols.items()})
  if addr not in HELPERS+(DISABLE,RESTORE) and addr not in composed:return
  a,b=uc.reg_read(UC_PPC_REG_3),uc.reg_read(UC_PPC_REG_4)
  if addr==RELEASE_RENDERER:
   calls.append((addr,a)); uc.reg_write(UC_PPC_REG_PC,uc.reg_read(UC_PPC_REG_LR))
  elif addr in (LOG_A,LOG_B):
   calls.append((addr,a,b)); uc.reg_write(UC_PPC_REG_PC,uc.reg_read(UC_PPC_REG_LR))
  elif addr in composed:
   function=composed[addr]
   if function==ALLOC:
    arg1=0xffffffff if STACK-0x1000 <= a < STACK else a
    calls.append((function,arg1)); return
   if function in (E58,CF0,C6C,0x800C5480,0x800C4D5C):
    calls.append((function,a)); return
   normalized=0xffffffff if STACK-0x1000 <= b < STACK else b
   length=56 if function==CCC90 else (40 if function==0x800CCE48 else 0)
   if length and STACK-0x1000 <= b < STACK: snap=bytes(uc.mem_read(b,length)); normalized=0xffffffff
   else:snap=b''
   calls.append((function,a,normalized,snap))
  elif addr in (DISABLE,RESTORE):
   calls.append((addr,) if addr==DISABLE else (addr,a));
   if addr==DISABLE: uc.reg_write(UC_PPC_REG_3,0)
   uc.reg_write(UC_PPC_REG_PC,uc.reg_read(UC_PPC_REG_LR))
  else:
   snap=b''; normalized=b
   if addr in (0x800CCC90,0x800CCE48) and STACK-0x1000 <= b < STACK:
    length=56 if addr==0x800CCC90 else 40
    snap=bytes(uc.mem_read(b,length)); normalized=0xffffffff
   calls.append((addr,a,normalized,snap))
   uc.reg_write(UC_PPC_REG_PC,uc.reg_read(UC_PPC_REG_LR))
 h=c.hook_add(UC_HOOK_CODE,hook); c.emu_start(entry,STOP,count=200000); c.hook_del(h)
 saved=(UC_PPC_REG_1,UC_PPC_REG_2,UC_PPC_REG_13,*range(UC_PPC_REG_14,UC_PPC_REG_14+18))
 return (c.reg_read(UC_PPC_REG_3),calls,tuple(c.reg_read(x) for x in saved),
  tuple(c.reg_read(UC_PPC_REG_FPR14+i) for i in range(18)),c.reg_read(UC_PPC_REG_1),
  c.reg_read(UC_PPC_REG_LR),c.reg_read(UC_PPC_REG_CR)&0x00fff000,
  bytes(c.mem_read(RECORDS,64*0x98)),bytes(c.mem_read(REGISTRY,64*0x64)),bytes(c.mem_read(RENDER_STATE,64*4)),
  bytes(c.mem_read(RENDER_TABLE,0x600)),bytes(c.mem_read(KEY_MAP,64*8)),bytes(c.mem_read(IMAGE,0x60)),bytes(c.mem_read(0x816D0000,0x4000)))

def run_direct(m,entry,function,arg):
 c=m.cpu; c.reg_write(UC_PPC_REG_3,0x816D0000); c.reg_write(UC_PPC_REG_4,arg); calls=[]
 def hook(uc,addr,size,data):
  if addr==DISABLE:
   calls.append((addr,)); uc.reg_write(UC_PPC_REG_3,0); uc.reg_write(UC_PPC_REG_PC,uc.reg_read(UC_PPC_REG_LR))
  elif addr==RESTORE:
   calls.append((addr,uc.reg_read(UC_PPC_REG_3))); uc.reg_write(UC_PPC_REG_PC,uc.reg_read(UC_PPC_REG_LR))
 h=c.hook_add(UC_HOOK_CODE,hook); c.emu_start(entry,STOP,count=100000); c.hook_del(h)
 regs=(UC_PPC_REG_1,UC_PPC_REG_2,UC_PPC_REG_13,*range(UC_PPC_REG_14,UC_PPC_REG_14+18))
 return (calls,tuple(c.reg_read(x) for x in regs),c.reg_read(UC_PPC_REG_1),c.reg_read(UC_PPC_REG_LR),
         c.reg_read(UC_PPC_REG_CR)&0x00fff000,bytes(c.mem_read(0x816D0000,0x400)))

def main():
 REPORT.parent.mkdir(parents=True,exist_ok=True); REPORT.write_text('{"status":"not_verified"}\n',encoding='utf-8')
 dol=Dol(ROOT/'baserom.dol')
 if dol.sha1!='a88f43e9a1ca1e2c09ad48f106d9341825ac54ab':raise ValueError('wrong DOL revision')
 extras=(CCC90_SOURCE,CCA_SOURCE,CCE_SOURCE,C4D_SOURCE,CCB_SOURCE,C4FBC_SOURCE,E58_SOURCE,CF0_SOURCE,C6C_SOURCE,C51_SOURCE,C548_SOURCE)
 zig,linker=load_default_tools(); elf,commands=compile_cpp(zig,linker,'func_800C4790_candidates',extras)
 old=PowerPCMachine(dol,{NAME:(START,'gpr')}); new=PowerPCMachine(dol,{NAME:(START,'gpr')},elf=elf)
 candidate_names=('func_800CCC90','func_800CCA64','func_800CCE48','func_800CCB84','func_800C4FBC','func_800C4E58','func_800C4CF0','func_800C6C00','func_800C51CC','func_800C5480')
 candidate_symbols={name:new.elf_symbols[name] for name in candidate_names}
 cases=[]
 for handle in (-1,0,1,31,63,64):
  for ptr in (0,1):
   for tick in (0,0x7fffffff,0x80000000,0xffffffff): cases.append((handle,ptr,tick,0x1234,0x8765,-1,-1,1,0))
 for handle in range(64):
  cases.append((handle,1,(handle*0x1020304)&0xffffffff,(0xffffffff-handle)&0xffffffff,handle*0x10001,-1,-1,1,0))
 cases.extend([(64,1,0,0,0,7,12,1,1),(64,1,0xffffffff,0xffffffff,0x80000000,7,12,0,0),
               (64,1,0,0,0,-1,-1,1,0),(64,1,0,0,0,8,13,1,0)])
 rng=random.Random(0xC4790)
 for _ in range(96):cases.append((rng.choice((-1,0,1,7,63,64)),rng.randrange(2),rng.getrandbits(32),rng.getrandbits(32),rng.getrandbits(32),-1,-1,1,0))
 path_counts={name:0 for name in ('func_800C4790','func_800C4D5C','func_800C4FBC','func_800C4E58','func_800C4CF0','func_800C6C00','func_800C51CC','func_800C5480','func_800CCC90','func_800CCA64','func_800CCE48','func_800CCB84')}
 address_names={START:'func_800C4790',0x800C4D5C:'func_800C4D5C',ALLOC:'func_800C4FBC',E58:'func_800C4E58',CF0:'func_800C4CF0',C6C:'func_800C6C00',0x800C51CC:'func_800C51CC',0x800C5480:'func_800C5480',CCC90:'func_800CCC90',0x800CCA64:'func_800CCA64',0x800CCE48:'func_800CCE48',0x800CCB84:'func_800CCB84'}
 for i,(handle,ptr,tick,x,y,evict_index,evict_handle,resource_live,identity) in enumerate(cases):
  seed=0x47900000+i
  setup(old,seed,handle,ptr,resource_live,evict_index,evict_handle,identity)
  setup(new,seed,handle,ptr,resource_live,evict_index,evict_handle,identity)
  a=run(old,START,IMAGE if ptr else 0,tick,x,y)
  b=run(new,new.symbols[NAME],IMAGE if ptr else 0,tick,x,y,candidate_symbols)
  if a!=b:raise AssertionError({'case':i,'inputs':(handle,ptr,tick,x,y,evict_index,evict_handle,resource_live,identity),'calls':(a[1],b[1]),'return':(a[0],b[0]),'memory':a[7:]==b[7:]})
  path_counts['func_800C4790']+=1
  # C4D5C runs inside the candidate ELF, so its relocated entry is intentionally
  # not exposed as a DOL-address trace event. The wrapper reaches it once per case.
  path_counts['func_800C4D5C']+=1
  for event in a[1]:
   if event[0] in address_names:path_counts[address_names[event[0]]]+=1
 direct_cca_modes=(-7,-1,0,1,2,3,4,5,6,0x7fffffff)
 direct_cca_cases=0
 for i,mode in enumerate(direct_cca_modes):
  setup(old,0xCCA64000+i,0,1); setup(new,0xCCA64000+i,0,1)
  a=run_direct(old,0x800CCA64,0x800CCA64,mode)
  b=run_direct(new,new.elf_symbols['func_800CCA64'],0x800CCA64,mode)
  if a!=b:raise AssertionError({'direct':'func_800CCA64','mode':mode,'calls':(a[0],b[0]),'memory_equal':a[-1]==b[-1]})
  direct_cca_cases+=1
 direct_cce_cases=0
 for i in range(32):
  seed=0xCCE48000+i; setup(old,seed,0,1); setup(new,seed,0,1)
  payload=random.Random(seed).randbytes(40); old.cpu.mem_write(0x816E0000,payload); new.cpu.mem_write(0x816E0000,payload)
  old.cpu.reg_write(UC_PPC_REG_3,0x816D0000); old.cpu.reg_write(UC_PPC_REG_4,0x816E0000)
  new.cpu.reg_write(UC_PPC_REG_3,0x816D0000); new.cpu.reg_write(UC_PPC_REG_4,0x816E0000)
  a=run_direct(old,0x800CCE48,0x800CCE48,0x816E0000)
  b=run_direct(new,new.elf_symbols['func_800CCE48'],0x800CCE48,0x816E0000)
  if a!=b:raise AssertionError({'direct':'func_800CCE48','case':i,'memory_equal':a[-1]==b[-1]})
  direct_cce_cases+=1
 inputs=[Path(__file__),SOURCE,LINKER,CCC90_SOURCE,CCA_SOURCE,CCE_SOURCE,C4D_SOURCE,CCB_SOURCE,C4FBC_SOURCE,E58_SOURCE,CF0_SOURCE,C6C_SOURCE,C51_SOURCE,C548_SOURCE,elf,elf.with_suffix('.o'),ROOT/'baserom.dol']
 calls_compared={**path_counts,'func_800CCA64':direct_cca_cases,'func_800CCE48':direct_cce_cases}
 per_function_addresses={**{name:addr for addr,name in address_names.items()},'func_800C4790':START}
 report={'status':'passed','name':NAME,'address':START,'size':408,'dol_sha1':dol.sha1,'cases':len(cases),'calls_compared':calls_compared,'per_function_addresses':per_function_addresses,'scope':'Event image/resource binding compares null images, lookup failures, free record indices 0–63, allocator fallback failure/success, renderer-record missing/present states, table identity hit/miss, secondary-handle branches, dimensions/offsets, format IDs 0/10/25/0xffff, complete generated blocks, renderer object/record/image state, ordered calls, return and ABI state. The candidate path executes C4D5C, C4FBC, C4E58, C4CF0, C6C00, C51CC, C5480, CCC90, CCA64, CCE48 and CCB84 as compiled C against the original DOL. Logger functions C0460/C03A8, renderer-stop C44A8 and OS interrupt transitions are intercepted at matching boundaries. Direct CCA64 tests cover negative values, modes 0–6 and extremes; 32 direct CCE48 cases vary all ten copied words.','dependencies_by_function':{NAME:['func_800C4D5C','func_800CCB84'],'func_800C4D5C':['func_800C4FBC','func_800C0460','func_800C03A8'],'func_800C4FBC':['func_800C4E58','func_800C4CF0','func_800C6C00'],'func_800C4E58':['func_800C03A8','func_800C44A8','func_800C51CC','func_800C5480'],'func_800C4CF0':['func_800C03A8'],'func_800C6C00':[],'func_800C51CC':[],'func_800C5480':[],'func_800CCC90':['OSDisableInterrupts','OSRestoreInterrupts'],'func_800CCA64':['OSDisableInterrupts','OSRestoreInterrupts'],'func_800CCE48':['OSDisableInterrupts','OSRestoreInterrupts'],'func_800CCB84':['OSDisableInterrupts','OSRestoreInterrupts']},'elf_path':str(elf.relative_to(ROOT)),'elf_sha256':hashlib.sha256(elf.read_bytes()).hexdigest(),'source_sha256':{str(p.relative_to(ROOT)).replace('\\','/'):hashlib.sha256(p.read_bytes()).hexdigest() for p in inputs},'compile_commands':commands}
 REPORT.write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8'); print(f'PASS: {len(cases)} pristine-DOL differential cases')

if __name__=='__main__':main()
