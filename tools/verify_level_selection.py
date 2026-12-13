"""Compare Quick level entry, arena scans and process with original instructions.

The 3D binding/reset/transition body and linked animation walker are boundaries.
Progression and tournament paths are outside this API's supported domain.
"""
import argparse
import copy
import hashlib
import itertools
import json
import random
import struct
import subprocess
from pathlib import Path
from native_pc import validate_native_build
from ppc_harness import ROOT,begin_report
from trace_level_selection import LevelTrace,LEVEL,OBJECT_BYTES,FUNCTIONS
from trace_frontend import FRONT
from trace_fonts import GLOBAL

STATE_BYTES=1652
SCALARS=("target","transitioning","direction","input_mask","footer_left","footer_right","title_visible","chooser_owner")
FIELDS=((0x25e,"B"),(0x25d,"B"),(0x25f,"B"),None,(0x35c,"H"),(0x3e8,"H"),(0x64,"I"),(0x3f0,"I"))


def pack(s):return s["frontend"]+struct.pack(">29I",*s["available"],*s["pressed"],*s["held"],*(s[k] for k in SCALARS))
def unpack(b):
    values=struct.unpack_from(">29I",b,1536)
    return {"frontend":b[:1536],"available":list(values[:13]),"pressed":list(values[13:17]),"held":list(values[17:21]),
            **dict(zip(SCALARS,values[21:]))}


class Original(LevelTrace):
    def call(self,op,state):
        self.state=state;self.effects=[];self.mask=state["input_mask"]
        data=bytearray(self.initial_level)
        for field,value in zip(FIELDS,(state[k] for k in SCALARS)):
            if field:struct.pack_into(">"+field[1],data,field[0],value)
        self.cpu.mem_write(LEVEL-16,b"\xa5"*16+data+b"\x5a"*16)
        self.cpu.mem_write(FRONT-16,b"\xaa"*16+state["frontend"]+b"\x55"*16)
        self.cpu.mem_write(GLOBAL+0x4fc,struct.pack(">I",0x81250000))
        self.cpu.mem_write(GLOBAL+0x2d894,struct.pack(">I",0x81290000))
        rules=struct.pack(">13I",*state["available"])
        self.cpu.mem_write(0x801a5bb8-16,b"\x39"*16+rules+b"\x93"*16)
        glob=bytes(self.cpu.mem_read(GLOBAL,0x2d8d0));self.record=True
        try:result=self.machine.call(list(FUNCTIONS)[op],LEVEL if op in(0,3) else LEVEL+0xac) or 0
        finally:self.record=False
        guarded=bytes(self.cpu.mem_read(LEVEL-16,OBJECT_BYTES+32));after=guarded[16:-16]
        front=bytes(self.cpu.mem_read(FRONT-16,0x620))
        if guarded[:16]!=b"\xa5"*16 or guarded[-16:]!=b"\x5a"*16 or front[:16]!=b"\xaa"*16 or front[-16:]!=b"\x55"*16:
            raise AssertionError("Level selector exceeded object bounds")
        expected=bytearray(data)
        out={**state,"frontend":front[16:-16],"input_mask":self.mask}
        for name,field in zip(SCALARS,FIELDS):
            if field:
                at,kind=field;out[name]=struct.unpack_from(">"+kind,after,at)[0]
                expected[at:at+struct.calcsize(kind)]=after[at:at+struct.calcsize(kind)]
        if after!=expected:raise AssertionError("Level selector changed unmodeled object fields")
        if bytes(self.cpu.mem_read(GLOBAL,len(glob)))!=glob:raise AssertionError("Level selector changed game globals")
        if bytes(self.cpu.mem_read(0x801a5bb8-16,84))!=b"\x39"*16+rules+b"\x93"*16:
            raise AssertionError("Level selector changed unlock rules")
        expected_front=bytearray(state["frontend"])
        for at,length in ((0x258,4),(0x5bd,1),(0x5bf,1)):expected_front[at:at+length]=out["frontend"][at:at+length]
        if out["frontend"]!=expected_front:raise AssertionError("Unmodeled level frontend write")
        return pack(out),result,self.effects


class Native:
    def __init__(self,exe):
        self.process=subprocess.Popen([str(exe),"--serve-level-selection"],stdin=subprocess.PIPE,stdout=subprocess.PIPE,
                                      stderr=subprocess.PIPE,creationflags=getattr(subprocess,"CREATE_NO_WINDOW",0))
    def call(self,op,data):
        self.process.stdin.write(struct.pack(">I",op)+data);self.process.stdin.flush()
        response=self.process.stdout.read(STATE_BYTES+12)
        if len(response)!=STATE_BYTES+12:raise RuntimeError("Incomplete native level response")
        status,result,count=struct.unpack_from(">3I",response)
        events=self.process.stdout.read(count*12)
        return status,response[12:],result,[list(struct.unpack_from(">3I",events,i*12)) for i in range(count)]
    def close(self):
        self.process.stdin.close();self.process.wait(timeout=5)


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument("--native-exe",type=Path,required=True);args=parser.parse_args()
    report_path=ROOT/"build/pc/level-selection-verification.json";begin_report(report_path)
    exe,_,sha=validate_native_build(args.native_exe);original=Original();native=Native(exe);rng=random.Random(0xFE18234)
    counts=[0]*4;effects_count=0;digest=hashlib.sha256();destinations={}
    def fixture(mask=8191,current=0,cpu=True):
        front=bytearray(rng.randbytes(1536));struct.pack_into(">I",front,0x5c,0);struct.pack_into(">I",front,0x5d0,0)
        front[0x5be]=4;front[0x5bc]=2;front[0x5bd]=current;struct.pack_into(">I",front,0x5e0,11)
        front[0x563]=1;front[0x57a]=1;front[0x560]=0;front[0x577]=int(cpu);front[0x56e]=0;front[0x585]=1
        return {"frontend":bytes(front),"available":[int(mask&(1<<n)!=0) for n in range(13)],"pressed":[0]*4,"held":[0]*4,
                "target":rng.randrange(13),"transitioning":0,"direction":rng.randrange(256),"input_mask":rng.getrandbits(32),
                "footer_left":rng.randrange(274),"footer_right":rng.randrange(274),"title_visible":rng.getrandbits(32),"chooser_owner":0}
    def compare(op,s):
        nonlocal effects_count
        before=pack(s);expected,result,events=original.call(op,s);status,actual,value,effects=native.call(op,before)
        if status or (actual,value,effects)!=(expected,result,events):
            diffs=[{"offset":i,"expected":x,"actual":y} for i,(x,y) in enumerate(zip(expected,actual)) if x!=y]
            (report_path.parent/"level-selection-failure.json").write_text(json.dumps({"operation":op,"input_hex":before.hex(),
                "status":status,"differences":diffs[:40],"expected_result":result,"result":value,"expected_effects":events,"effects":effects},indent=2)+"\n")
            raise AssertionError("Level selection mismatch; see level-selection-failure.json")
        counts[op]+=1;effects_count+=len(effects);digest.update(struct.pack(">I",op)+before+actual+struct.pack(">I",result))
        for e in effects:digest.update(struct.pack(">3I",*e))
        if op==3:destinations[str(result)]=destinations.get(str(result),0)+1
        return unpack(actual)
    try:
        for current in range(13):
            for cpu in (False,True):
                for groups in range(5):
                    s=fixture(current=current,cpu=cpu);front=bytearray(s["frontend"]);front[0x5bc]=groups
                    for g in range(groups):front[0x563+g*23]=1;front[0x560+g*23]=int(cpu and g!=0);front[0x56e+g*23]=g
                    s["frontend"]=bytes(front);s["chooser_owner"]=rng.getrandbits(32);compare(0,s)
        print("Quick level entry and packed controller ownership passed")
        for mask in range(1,8192):
            cpu=bool(mask&1)
            if cpu and not mask&~((1<<10)|(1<<12)):continue
            s=fixture(mask,mask%13,cpu)
            compare(1,s);compare(2,s)
        for target in range(13):
            for current in range(13):
                s=fixture(1<<target,current,False);compare(1,s);compare(2,s)
        print("Quick level scans: all 8,191 unlock masks passed")
        packed_cases=0
        for cuts in range(1,8):
            sizes=[];last=0
            for end in range(1,4):
                if cuts&(1<<(end-1)):sizes.append(end-last);last=end
            sizes.append(4-last)
            for cpu_mask,rotation in itertools.product(range(16),range(4)):
                s=fixture();front=bytearray(s["frontend"]);front[0x5bc]=len(sizes);slot=0
                for group,count in enumerate(sizes):
                    base=group*23;front[0x563+base]=count
                    for member in range(count):
                        front[0x560+base+member]=int(bool(cpu_mask&(1<<slot)))
                        front[0x56e+base+member]=(slot+rotation)%4;slot+=1
                s["frontend"]=bytes(front);s["held"][rotation]=8;s["pressed"][rotation]=2 if rotation&1 else 1
                compare(0,s);compare(1,s);compare(2,s);compare(3,s);packed_cases+=4
        for current,player,keys,held in itertools.product(range(13),range(4),range(8),range(4)):
            s=fixture(current=current);front=bytearray(s["frontend"]);front[0x56e]=player;s["frontend"]=bytes(front)
            s["pressed"][player]=keys;s["held"][player]=(8 if held&1 else 0)|(16 if held&2 else 0);compare(3,s)
        for n in range(512):
            s=fixture();s["transitioning"]=rng.randrange(256);s["pressed"]=[rng.getrandbits(6) for _ in range(4)]
            s["held"]=[rng.getrandbits(6) for _ in range(4)];front=bytearray(s["frontend"])
            if n%2:struct.pack_into(">I",front,0x5c,rng.getrandbits(32) or 1)
            s["frontend"]=bytes(front);compare(3,s)
        s=compare(0,fixture());stateful=512
        for n in range(stateful):
            s["held"]=[rng.choice((0,8,16,24)),0,0,0];s["pressed"]=[0]*4
            s=compare(3,s)
            # Explicit PC completion adapter outside the original geometry boundary.
            if s["transitioning"]:
                front=bytearray(s["frontend"]);front[0x5bd]=s["target"];s["frontend"]=bytes(front);s["transitioning"]=0
        rejected=[]
        cases=[]
        for at,value in ((0x5be,0),(0x5bd,13),(0x5bc,5),(0x563,5),(0x56e,4)):
            s=fixture();front=bytearray(s["frontend"]);front[at]=value;s["frontend"]=bytes(front);cases.append((3,pack(s)))
        for available in (0,(1<<10)|(1<<12)):
            s=fixture(available);cases.append((1,pack(s)))
        for op,before in cases:
            status,after,result,effects=native.call(op,before)
            if not status or after!=before or result or effects:raise AssertionError("Invalid level request was not rejected atomically")
            rejected.append(op)
        report={"status":"passed","dol_sha1":original.dol.sha1,"executable_sha256":sha,
                "source_sha256":{p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in ["tools/verify_level_selection.py","tools/trace_level_selection.py","tools/trace_frontend.py","tools/ppc_harness.py","port/level_selection.cpp","port/level_selection.h"]},
                "functions":list(FUNCTIONS),"calls_compared":dict(zip(FUNCTIONS,counts)),"total_calls":sum(counts),
                "boundary_effects_compared":effects_count,"unlock_masks":8191,"packed_roster_cases":packed_cases,"stateful_steps":stateful,
                "destination_counts":destinations,"malformed_or_nonterminating_cases_rejected":len(rejected),"comparison_sha256":digest.hexdigest(),
                "scope":"Quick mode4/tournament0 entry, controller mask, next/previous scans and process. Original unlock scans and transition flags execute; 3D binding/reset/transition body, linked updates and controller/sound platform operations are explicit boundaries. Progression, tournament, original 3D selector rendering and match runtime unimplemented."}
        report_path.write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8");print(json.dumps(report,indent=2))
    finally:native.close()


if __name__=="__main__":main()
