"""Compare native selection-frame animations, sine and shared RNG with the DOL."""
import argparse
import hashlib
import itertools
import json
import random
import struct
import subprocess
from pathlib import Path

from dol import Dol
from native_pc import validate_native_build
from ppc_harness import ROOT,begin_report
from trace_quick_match import QuickInitTrace,QUICK
from trace_fonts import GLOBAL
from verify_quick_match import FRONT
from verify_quick_selection import control_fields
from verify_quick_widgets import sync_images
from verify_quick_characters import CharacterTrace,RULES,TAIL_FIELDS,original_rules,pack as pack_characters,unpack as unpack_characters
from unicorn.ppc_const import UC_PPC_REG_FPR1,UC_PPC_REG_13

FUNCTIONS={"sparkles":(0x80011194,None),"costume_frame":(0x80012210,None),
           "portrait_frame":(0x800125ec,None),"walk":(0x80014408,"gpr"),
           "process":(0x8001ea6c,"gpr"),"sine":(0x800814ec,"fpr")}
ORDER=list(FUNCTIONS);STATE_BYTES=16704;RNG_STATE=0x80192480;RNG_INDEX=0x800fb5c0
P_FIELDS=(0x8d8,0x8dc,0x8e0,0x8e4,0x8e8)

def word(data,at):return struct.unpack_from(">I",data,at)[0]
def float_value(bits):return struct.unpack(">f",struct.pack(">I",bits))[0]
def float_bits(value):return struct.unpack(">I",struct.pack(">f",value))[0]
def sparkle_base(kind,slot):return (0x8ac+slot*0x8f0+0x308) if kind==0 else (0x426c+slot*0x740+0x150)
def sparkle_rows(animation):return animation["angle"]+animation["delta"]+animation["alpha"]
def pack(state):
    data=pack_characters(state)+struct.pack(">5I",*state["spark_assets"])+struct.pack(">625I",*state["random"])
    data+=b"".join(struct.pack(">60I",*sparkle_rows(a)) for a in state["costume_frames"])
    for p in state["portrait_frames"]:
        data+=struct.pack(">6I",*p["tail"])+b"".join(struct.pack(">8I",*i) for i in p["sprites"])
        data+=b"".join(struct.pack(">4I",*c) for c in p["colors"])
        data+=b"".join(struct.pack(">8I",*i) for i in p["sparkle"]["sprites"])+struct.pack(">60I",*sparkle_rows(p["sparkle"]))
    if len(data)!=STATE_BYTES:raise AssertionError("Frame packet size changed")
    return data
def unpack(data):
    state=unpack_characters(data[:7496]);at=7496
    state["spark_assets"]=list(struct.unpack_from(">5I",data,at));at+=20
    state["random"]=list(struct.unpack_from(">625I",data,at));at+=2500
    state["costume_frames"]=[]
    for n in range(4):
        fields=list(struct.unpack_from(">60I",data,at));at+=240
        state["costume_frames"].append({"angle":fields[:20],"delta":fields[20:40],"alpha":fields[40:]})
    state["portrait_frames"]=[]
    for n in range(4):
        tail=list(struct.unpack_from(">6I",data,at));at+=24
        sprites=[list(struct.unpack_from(">8I",data,at+j*32)) for j in range(11)];at+=352
        colors=[list(struct.unpack_from(">4I",data,at+j*16)) for j in range(11)];at+=176
        images=[list(struct.unpack_from(">8I",data,at+j*32)) for j in range(20)];at+=640
        fields=list(struct.unpack_from(">60I",data,at));at+=240
        state["portrait_frames"].append({"tail":tail,"sprites":sprites,"colors":colors,
            "sparkle":{"sprites":images,"angle":fields[:20],"delta":fields[20:40],"alpha":fields[40:]}})
    return state
def sync_portrait_aliases(state):
    offsets=(0x8ac,0x119c,0x1a8c,0x237c)
    for slot,at in enumerate(offsets):
        node=state["offsets"].index(at);image=state["portrait_frames"][slot]["sprites"][0]
        state["controls"][node][6]=image[2]>>16;state["controls"][node][7]=(image[5]>>8)&255

class FrameTrace(CharacterTrace):
    def __init__(self,dol,snapshot):
        super().__init__(dol,snapshot);self.machine.functions.update(FUNCTIONS)
        self.machine.symbols.update({n:v[0] for n,v in FUNCTIONS.items()})
        self.frame_operation=0;self.sparkle_active=False;self.sizing=None;self.sine_argument=0
    def costume_texture(self,shader):return 22 if shader==32 else super().costume_texture(shader)
    def prepare_object(self,data,state):
        super().prepare_object(data,state)
        for kind in (0,1):
            for slot in range(4):
                base=sparkle_base(kind,slot);a=state["portrait_frames"][slot]["sparkle"] if kind==0 else state["costume_frames"][slot]
                for i in range(20):
                    struct.pack_into(">I",data,base+0x74+i*4,a["angle"][i]);struct.pack_into(">I",data,base+0xc4+i*4,a["delta"][i])
                    struct.pack_into(">I",data,base+0x490+i*16,a["alpha"][i])
                    if kind==0:
                        image=a["sprites"][i];struct.pack_into(">8I",data,base+0x114+i*0x2c,FRONT+0x468,32 if image[1] else 10,*image[2:])
        for slot,p in enumerate(state["portrait_frames"]):
            base=0x8ac+slot*0x8f0
            for at,value in zip(P_FIELDS,p["tail"]):struct.pack_into(">I",data,base+at,value)
            data[base+0x8ee]=p["tail"][5]
            for i,image in enumerate(p["sprites"]):struct.pack_into(">8I",data,base+0x74+i*0x2c,FRONT+0x468,10+image[1],*image[2:])
            for i,color in enumerate(p["colors"]):struct.pack_into(">4I",data,base+0x258+i*16,*color)
    def extract_object(self,after,output):
        super().extract_object(after,output)
        output["portrait_frames"]=[];output["costume_frames"]=[]
        for kind in (0,1):
            for slot in range(4):
                base=sparkle_base(kind,slot)
                animation={"angle":[word(after,base+0x74+i*4) for i in range(20)],
                           "delta":[word(after,base+0xc4+i*4) for i in range(20)],
                           "alpha":[word(after,base+0x490+i*16) for i in range(20)]}
                if kind==1:output["costume_frames"].append(animation);continue
                animation["sprites"]=[]
                for i in range(20):
                    image=list(struct.unpack_from(">8I",after,base+0x114+i*0x2c))
                    if image[0]!=FRONT+0x468 or image[1] not in (10,32):raise AssertionError("Foreign sparkle image")
                    animation["sprites"].append([1,int(image[1]==32),*image[2:]])
                base=0x8ac+slot*0x8f0;images=[]
                for i in range(11):
                    image=list(struct.unpack_from(">8I",after,base+0x74+i*0x2c))
                    if image[0]!=FRONT+0x468 or not 10<=image[1]<=31:raise AssertionError("Foreign portrait image")
                    images.append([1,image[1]-10,*image[2:]])
                output["portrait_frames"].append({"tail":[word(after,base+at) for at in P_FIELDS]+[after[base+0x8ee]],
                    "sprites":images,"colors":[list(struct.unpack_from(">4I",after,base+0x258+i*16)) for i in range(11)],"sparkle":animation})
        output["random"]=[word(bytes(self.cpu.mem_read(RNG_INDEX,4)),0)]+list(struct.unpack(">624I",self.cpu.mem_read(RNG_STATE,2496)))
        for at,expected in self.frame_guards.items():
            if bytes(self.cpu.mem_read(at,len(expected)))!=expected:raise AssertionError(f"Frame global guard changed at{at:#x}")
        self.output_frame=output
    def extra_writes(self,operation):
        allowed=super().extra_writes(operation)
        for kind in (0,1):
            for slot in range(4):
                base=sparkle_base(kind,slot)
                for i in range(20):
                    for at,length in ((base+0x74+i*4,4),(base+0xc4+i*4,4),(base+0x490+i*16,4),
                                      (base+0x114+i*0x2c+4,20)):
                        allowed.update(range(at,at+length))
        for slot in range(4):
            base=0x8ac+slot*0x8f0
            allowed.update(range(base+0x8d8,base+0x8e4))
            for i in range(11):
                allowed.update(range(base+0x74+i*0x2c+8,base+0x74+i*0x2c+32))
                allowed.update(range(base+0x258+i*16+12,base+0x258+i*16+16))
        return allowed
    def invoke(self,operation,slot):
        state=self.selection_state;rules=bytes(v for row in state["costume_rules"] for v in row)+bytes(2)+struct.pack(">11I",*state["available"])
        self.rules_guard=b"\x93"*12+struct.pack(">I",GLOBAL)+rules+b"\x39"*16;self.cpu.mem_write(RULES-16,self.rules_guard)
        self.frame_guards={RNG_STATE-16:b"\x51"*16,RNG_STATE+2496:b"\x15"*16,
            RNG_INDEX-16:bytes(self.cpu.mem_read(RNG_INDEX-16,16)),RNG_INDEX+4:bytes(self.cpu.mem_read(RNG_INDEX+4,16)),
            0x801a5bec:b"\x27"*16,0x801a5c00:b"\x72"*16}
        for at,data in self.frame_guards.items():self.cpu.mem_write(at,data)
        self.cpu.mem_write(0x801a5bfc,struct.pack(">I",state["spark_assets"][0]))
        self.cpu.mem_write(RNG_INDEX,struct.pack(">I",state["random"][0]));self.cpu.mem_write(RNG_STATE,struct.pack(">624I",*state["random"][1:]))
        self.sparkle_active=False;self.sizing=None;op=self.frame_operation
        args=(QUICK+sparkle_base(0,slot),) if op==0 else (QUICK+0x426c+slot*0x740,) if op==1 else (QUICK+0x8ac+slot*0x8f0,) if op==2 else (QUICK,slot)
        if op==5:
            value=float_value(state["portrait_frames"][slot]["tail"][1])
            self.cpu.reg_write(UC_PPC_REG_FPR1,struct.unpack(">Q",struct.pack(">d",value))[0]);args=()
        result=self.machine.call(ORDER[op],*args) or 0
        if op==5:result=float_bits(struct.unpack(">d",struct.pack(">Q",result))[0])
        return result
    def fpr(self):return struct.unpack(">d",struct.pack(">Q",self.cpu.reg_read(UC_PPC_REG_FPR1)))[0]
    def hook(self,cpu,pc,size,user):
        if pc==0x80014408:
            if self.frame_operation==4:self.effects.append([1,0,0])
            return
        if pc==0x80011194:self.sparkle_active=True
        elif pc==0x80011270:self.sparkle_active=False
        elif pc==0x80010254:
            address=self.reg(3)-QUICK;self.sizing=None
            for kind in (0,1):
                for slot in range(4):
                    offset=address-sparkle_base(kind,slot)-0x114
                    if 0<=offset<20*0x2c and offset%0x2c==0:self.sizing=("sparkle",offset//0x2c)
            for slot in range(4):
                offset=address-0x8ac-slot*0x8f0-0x74
                if 0<=offset<11*0x2c and offset%0x2c==0:self.sizing=("portrait",offset//0x2c)
            return
        elif pc==0x800b6c24 and self.sparkle_active:
            label=bytes(cpu.mem_read(self.reg(4),4));texture={b"SPRK":0,b"SPR2":1}.get(label)
            if texture is None or self.reg(3)!=FRONT+0x468:raise AssertionError("Unexpected sparkle lookup")
            self.effects.append([21,self.reg(26),texture]);self.finish(32 if texture else 10);return
        elif pc in (0x800b42a4,0x800b425c) and self.sizing:
            shader=self.reg(3);high=int(pc==0x800b425c)
            if self.reg(4)!=FRONT+0x468:raise AssertionError("Unexpected frame texture file")
            if self.sizing[0]=="sparkle" and self.sparkle_active:
                texture=int(shader==32)
                if shader not in (10,32):raise AssertionError("Unexpected sparkle texture")
                value=self.selection_state["spark_assets"][1+texture*2+high]
                self.effects.append([23 if high else 22,texture,value])
            else:
                texture=22 if shader==32 else shader-10
                dims=self.selection_state["spark_assets"][3:5] if texture==22 else self.selection_state["dimensions"][texture]
                value=dims[high];self.effects.append([20 if high else 19,texture,value])
            self.finish(value);return
        elif pc==0x80011250:self.effects.append([24,self.reg(26),self.reg(3)])
        elif pc==0x800814ec:
            self.cpu.reg_write(UC_PPC_REG_13,0x802613a0)
            if self.frame_operation!=5:self.sine_argument=float_bits(self.fpr())
        elif pc==0x80012690:self.effects.append([25,self.sine_argument,float_bits(self.fpr())])
        else:super().hook(cpu,pc,size,user)
    # CharacterTrace returns the invoked result through its call chain. Keep it
    # before the full extended state is assembled.
    def call(self,op,slot,state):
        self.frame_operation=op;_,result,effects=super().call(0,slot,state)
        return pack(self.output_frame),result,effects

class NativeFrames:
    def __init__(self,executable):
        self.process=subprocess.Popen([str(executable),"--serve-quick-frames"],stdin=subprocess.PIPE,stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,creationflags=getattr(subprocess,"CREATE_NO_WINDOW",0))
    def call(self,op,slot,data):
        self.process.stdin.write(struct.pack(">2I",op,slot)+data);self.process.stdin.flush();response=self.process.stdout.read(STATE_BYTES+12)
        if len(response)!=STATE_BYTES+12:raise RuntimeError("Incomplete frame response")
        status,result,count=struct.unpack_from(">3I",response);events=self.process.stdout.read(count*12)
        if len(events)!=count*12:raise RuntimeError("Incomplete frame effects")
        return status,response[12:],result,[list(e) for e in struct.iter_unpack(">3I",events)]
    def close(self):
        self.process.stdin.close();self.process.wait(timeout=5)
        if self.process.returncode:raise RuntimeError(f"Frame host exited{self.process.returncode}")

def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument("--native-exe",type=Path,required=True);args=parser.parse_args()
    report_path=ROOT/"build/pc/quick-frame-verification.json";begin_report(report_path)
    executable,_,sha256=validate_native_build(args.native_exe);dol=Dol(ROOT/"baserom.dol");snapshot=QuickInitTrace()
    _,costume_rules,available=original_rules(dol);original=FrameTrace(dol,snapshot);native=NativeFrames(executable)
    rng=random.Random(0xFE125EC);counts=[0]*6;effect_count=0;digest=hashlib.sha256();destinations={};effect_counts={}
    def read_spark(base):
        images=[]
        for i in range(20):
            image=list(struct.unpack_from(">8I",snapshot.initial_quick,base+0x114+i*0x2c));images.append([1,0,*image[2:]])
        return {"sprites":images,"angle":[word(snapshot.initial_quick,base+0x74+i*4) for i in range(20)],
            "delta":[word(snapshot.initial_quick,base+0xc4+i*4) for i in range(20)],"alpha":[word(snapshot.initial_quick,base+0x490+i*16) for i in range(20)]}
    def fixture():
        front=bytearray(rng.randbytes(0x600));front[0x5be]=1;struct.pack_into(">I",front,0x5d0,0);saved=bytearray(rng.randbytes(24))
        for i in range(4):front[0x56b+i*0x17]=i%2;saved[i*6]=i%2
        match={"mode":0,"types":[0,1,2,2],"teams":[0,1,2,3],"suffix":snapshot.initial_quick[0xaa],"popup":0,
            "saved":bytes(saved),"columns":[0,1,2,3],"rows":[1]*4,"frontend":bytes(front),"connected":[1]*4,"pressed":[0]*4,"update_result":11}
        state={"match":match,"current":[5,10,15,20],"per_player":1,"widget_results":[11]*4,"offsets":original.offsets,
            "controls":[control_fields(snapshot.initial_quick,o) for o in original.offsets],"images":[],"costumes":[],"portraits":[],
            "available":list(available),"costume_rules":[list(costume_rules[i*6:i*6+6]) for i in range(11)],
            "dimensions":[[snapshot.fe_textures[name]["width"],snapshot.fe_textures[name]["height"]] for name in snapshot.fe_labels],
            "spark_assets":[0,128,128,128,128],"random":[625]+[rng.getrandbits(32) for _ in range(624)],
            "costume_frames":[],"portrait_frames":[]}
        for slot in range(4):
            image=list(struct.unpack_from(">8I",snapshot.initial_quick,0x1cc+slot*0xa0+0x74));state["images"].append([1,image[1]-28,*image[2:]])
            base=0x426c+slot*0x740;costume_spark=read_spark(base+0x150)
            state["costumes"].append({"tail":[struct.unpack_from(">"+kind,snapshot.initial_quick,base+at)[0] for at,kind in TAIL_FIELDS],"sprites":costume_spark.pop("sprites")})
            state["costume_frames"].append(costume_spark);base=0x8ac+slot*0x8f0
            state["portraits"].append(snapshot.initial_quick[base+0x8ed]);images=[]
            for i in range(11):
                image=list(struct.unpack_from(">8I",snapshot.initial_quick,base+0x74+i*0x2c));images.append([1,image[1]-10,*image[2:]])
            state["portrait_frames"].append({"tail":[word(snapshot.initial_quick,base+at) for at in P_FIELDS]+[snapshot.initial_quick[base+0x8ee]],
                "sprites":images,"colors":[list(struct.unpack_from(">4I",snapshot.initial_quick,base+0x258+i*16)) for i in range(11)],"sparkle":read_spark(base+0x308)})
        sync_images(state);sync_portrait_aliases(state);return state
    def compare(op,state,slot=0):
        nonlocal effect_count
        before=pack(state);expected,expected_result,expected_effects=original.call(op,slot,state);status,actual,result,effects=native.call(op,slot,before)
        if status or (actual,result,effects)!=(expected,expected_result,expected_effects):
            diffs=[{"offset":i,"expected":e,"actual":a} for i,(e,a) in enumerate(zip(expected,actual)) if e!=a]
            (report_path.parent/"quick-frame-failure.json").write_text(json.dumps({"operation":ORDER[op],"slot":slot,"input_hex":before.hex(),
                "status":status,"differences":diffs[:80],"expected_result":expected_result,"result":result,
                "expected_effects":expected_effects,"effects":effects},indent=2)+"\n")
            raise AssertionError("Quick frame mismatch; see quick-frame-failure.json")
        counts[op]+=1;effect_count+=len(effects)
        if op in(3,4):destinations[str(result)]=destinations.get(str(result),0)+1
        for effect in effects:effect_counts[str(effect[0])]=effect_counts.get(str(effect[0]),0)+1
        digest.update(struct.pack(">2I",op,slot)+before+actual+struct.pack(">I",result))
        for effect in effects:digest.update(struct.pack(">3I",*effect))
        updated=unpack(actual);updated["offsets"]=original.offsets;return updated
    try:
        # Verify the real native math kernels, including reduced arguments and
        # branch neighborhoods; original libc sine executes without a hook.
        sine_inputs=[float_bits(i/8*3.1415927410125732/180) for i in range(2881)]
        sine_inputs+=[float_bits(rng.uniform(-200,200)) for _ in range(2048)]
        for center in(0,0x00800000,0x31ffffff,0x3f490fd8,0x4016cbe3,0x4016cbe4,0x43490f80):
            sine_inputs+=[max(0,center+d) for d in(-2,-1,0,1,2) if 0<=center+d<=0x43490f80]
        for bits in sine_inputs:
            state=fixture();state["portrait_frames"][0]["tail"][1]=bits;compare(5,state)
            if bits<0x43490f7f:
                state["portrait_frames"][0]["tail"][1]=bits|0x80000000;compare(5,state)
        print(f"Quick native sine: {counts[5]} exact comparisons passed",flush=True)
        for trial in range(256):
            state=fixture();slot=trial%4;state["spark_assets"][0]=rng.choice((0,1,2,0xffffffff));state["random"][0]=(0,1,622,623,624,625)[trial%6]
            a=state["portrait_frames"][slot]["sparkle"]
            for i in range(20):
                a["angle"][i]=rng.getrandbits(32);a["alpha"][i]=rng.choice((0,1,127,128,0xffffffff,rng.getrandbits(32)))
                a["delta"][i]=rng.choice((0,1,0xffffffff,(-a["alpha"][i])&0xffffffff,rng.getrandbits(32)))
                a["sprites"][i][2:]=[float_bits(rng.uniform(-2,2)) for _ in range(6)]
            compare(0,state,slot)
        for slot,visible,mode in itertools.product(range(4),(0,1,2),(0,1,2,0xffffffff)):
            state=fixture();state["controls"][original.offsets.index(0x426c+slot*0x740)][0]=visible;state["spark_assets"][0]=mode;compare(1,state,slot)
        for slot,character,visible,selected,variant in itertools.product(range(4),list(range(11))+[255],(0,1,2),(0,1),range(4)):
            state=fixture();state["portraits"][slot]=character;c=state["controls"][original.offsets.index(0x8ac+slot*0x8f0)]
            c[0],c[3]=visible,selected;state["spark_assets"][0]=variant%2;p=state["portrait_frames"][slot]
            p["tail"]=[float_bits(rng.uniform(-20,20)),float_bits(rng.choice((0,90,180,359,360,720,-90,10000))),
                        float_bits(rng.uniform(-2,2)),float_bits(rng.uniform(-1,1)),float_bits(rng.uniform(-1,1)),(0,4,127,255)[variant]]
            for color in p["colors"]:color[3]=rng.choice((0,1,127,128,0xffffffff))
            compare(2,state,slot)
        print("Quick sparkle, costume and portrait frame methods passed",flush=True)
        for mask,mode in itertools.product(range(16),(0,1,2,0xffffffff)):
            state=fixture();state["spark_assets"][0]=mode
            for slot in range(4):
                state["controls"][original.offsets.index(0x8ac+slot*0x8f0)][0]=int(bool(mask&(1<<slot)))
                state["controls"][original.offsets.index(0x426c+slot*0x740)][0]=int(bool(mask&(1<<slot)))
            compare(3,state)
        stateful_steps=256;state=fixture()
        for trial in range(stateful_steps):
            state["spark_assets"][0]=trial%2;state["match"]["connected"]=[rng.choice((0,1,2)) for _ in range(4)]
            state["match"]["pressed"]=[rng.randrange(512) for _ in range(4)];state["per_player"]=trial%2
            state=compare(4,state)
        for tournament,player,popup in itertools.product((0,1),range(4),range(8)):
            state=fixture();front=bytearray(state["match"]["frontend"]);struct.pack_into(">I",front,0x5d0,tournament);state["match"]["frontend"]=bytes(front)
            state["match"]["popup"]=popup;state["match"]["pressed"][player]=2 if popup else 1;compare(4,state)
        bad_requests=[];good=pack(fixture())
        for at,value in((7500,0),(7504,4097),(7516,626),(10976,0x7fc00000),(10996,256),(11000,0),(11004,22),
                         (11008,0x7f800000),(11532,2)):
            bad=bytearray(good);struct.pack_into(">I",bad,at,value);bad_requests.append((0,0,bytes(bad)))
        for bits in(0x43490f81,0xc3490f81,0x7f800000,0xff800000,0x7fc00000):
            state=fixture();state["portrait_frames"][0]["tail"][1]=bits;bad_requests.append((5,0,pack(state)))
        state=fixture();state["portrait_frames"][0]["tail"][1]=float_bits(20000);bad_requests.append((2,0,pack(state)))
        bad_requests+=[(6,0,good),(0,4,good)]
        for op,slot,data in bad_requests:
            status,echoed,result,effects=native.call(op,slot,data)
            if(status,echoed,result,effects)!=(1,data,0,[]):raise AssertionError("Malformed/out-of-domain frame request not atomically rejected")
    finally:native.close()
    if not {"4","11","12","16"}.issubset(destinations):raise AssertionError("Missing frame destinations")
    if not all(effect_counts.get(str(i),0) for i in range(21,26)):raise AssertionError("Missing new frame effect coverage")
    sources=["tools/verify_quick_frames.py","tools/verify_quick_characters.py","tools/verify_quick_widgets.py","tools/verify_quick_selection.py",
        "tools/verify_quick_match.py","tools/trace_quick_match.py","tools/trace_frontend.py","tools/trace_fonts.py","tools/trace_gmf.py",
        "tools/analyze_startup.py","tools/ppc_harness.py","tools/native_pc.py","tools/dol.py"]
    report={"status":"passed","dol_sha1":dol.sha1,"executable_sha256":sha256,"source_sha256":{p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in sources},
        "data":{"path":"GFX/FE/FE.gmf","sha256":hashlib.sha256((ROOT/"game/assets/files/GFX/FE/FE.gmf").read_bytes()).hexdigest()},
        "functions":{name:hex(at) for name,(at,_) in FUNCTIONS.items()},"calls_compared":dict(zip(ORDER,counts)),"total_calls":sum(counts),
        "boundary_effects_compared":effect_count,"effect_counts":effect_counts,"destination_counts":destinations,"stateful_steps":stateful_steps,
        "malformed_cases_rejected":len(bad_requests),"comparison_sha256":digest.hexdigest(),"control_count":51,"sparkle_controls":8,
        "rng_words_compared":624,"sine_domain":"finite |angle| <= float bits0x43490f80 (~201.061 radians)",
        "scope":"Native sparkle/portrait/costume update, complete51-control walker and integrated input/start flow. Actual original sine, random number and sprite sizing bodies execute. Complete shared RNG state compared. Legacy APIs retain earlier boundaries. Complete Quick rendering/entry, persistent saves, hardware input, audio, match loading and gameplay remain pending."}
    report_path.write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8");print(json.dumps(report,indent=2))

if __name__=="__main__":main()
