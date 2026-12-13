"""Compare native character/costume selection and reset with the original DOL."""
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
from ppc_harness import ROOT, PowerPCMachine, begin_report
from trace_quick_match import QuickInitTrace, QUICK
from trace_fonts import GLOBAL
from verify_quick_match import FRONT
from verify_quick_selection import control_fields
from verify_quick_widgets import WidgetTrace, pack as pack_widgets, unpack as unpack_widgets, sync_images

RULES = 0x801a5b48
FUNCTIONS = {"reset":(0x80011dd4,None), "previous_costume":(0x80012240,None),
             "next_costume":(0x800122cc,None), "apply_costume":(0x80012358,None),
             "mark_update":(0x800123a8,None), "previous_character":(0x80012988,None),
             "next_character":(0x8001288c,None), "character_input":(0x8002103c,None),
             "costume_input":(0x8002195c,None), "dispatch":(0x80020978,"gpr"),
             "update":(0x8001facc,"gpr"), "process":(0x8001ea6c,"gpr")}
ORDER = list(FUNCTIONS)
STATE_BYTES = 7496
TAIL_FIELDS = ((0x738,"B"),(0x739,"B"),(0x73a,"B"),(0x73c,"I"),(0x724,"I"),
               (0x728,"I"),(0x72c,"I"),(0x730,"I"),(0x734,"I"))


def pack(state):
    rules = struct.pack(">11I",*state["available"]) + bytes(v for row in state["costume_rules"] for v in row) + bytes(2)
    costumes = b"".join(struct.pack(">9I",*c["tail"]) + b"".join(struct.pack(">8I",*i) for i in c["sprites"])
                         for c in state["costumes"])
    return pack_widgets(state)+rules+costumes+struct.pack(">4I",*state["portraits"])+b"".join(
        struct.pack(">2I",*d) for d in state["dimensions"])


def unpack(data):
    state=unpack_widgets(data[:4488]); state["available"]=list(struct.unpack_from(">11I",data,4488))
    state["costume_rules"]=[list(data[4532+n*6:4538+n*6]) for n in range(11)]
    state["costumes"]=[]
    for n in range(4):
        at=4600+n*676
        state["costumes"].append({"tail":list(struct.unpack_from(">9I",data,at)),
                                  "sprites":[list(struct.unpack_from(">8I",data,at+36+j*32)) for j in range(20)]})
    state["portraits"]=list(struct.unpack_from(">4I",data,7304))
    state["dimensions"]=[list(struct.unpack_from(">2I",data,7320+n*8)) for n in range(22)]
    return state


def original_rules(dol):
    machine=PowerPCMachine(dol,{"default":(0x80029b14,None),"all":(0x80029b8c,None)})
    machine.call("default"); default=bytes(machine.cpu.mem_read(RULES,0xd0))
    machine.call("all",1); all_costumes=bytes(machine.cpu.mem_read(RULES,0xd0))
    machine.functions["all_characters"]=(0x80029aa0,None); machine.symbols["all_characters"]=0x80029aa0
    machine.call("all_characters")
    fully_unlocked=struct.unpack(">11I",bytes(machine.cpu.mem_read(RULES+0x44,44)))
    if fully_unlocked!=struct.unpack_from(">11I",dol.read(0x80173e90,0xd0),0x44):
        raise AssertionError("Original unlock initializer disagrees with its data table")
    return default,all_costumes,fully_unlocked


class CharacterTrace(WidgetTrace):
    def costume_texture(self, shader):
        if not 10 <= shader <= 31: raise AssertionError("Foreign costume image binding")
        return shader - 10
    def __init__(self,dol,snapshot):
        super().__init__(dol,snapshot)
        self.machine.functions.update(FUNCTIONS); self.machine.symbols.update({n:v[0] for n,v in FUNCTIONS.items()})
        self.character_operation=0; self.costume_sizing=False

    def prepare_object(self,data,state):
        super().prepare_object(data,state)
        for n,c in enumerate(state["costumes"]):
            base=0x426c+n*0x740
            for (at,kind),value in zip(TAIL_FIELDS,c["tail"]): struct.pack_into(">"+kind,data,base+at,value)
            for j,image in enumerate(c["sprites"]):
                struct.pack_into(">8I",data,base+0x264+j*0x2c,FRONT+0x468,10+image[1],*image[2:])
            data[0x8ac+n*0x8f0+0x8ed]=state["portraits"][n]

    def extract_object(self,after,output):
        super().extract_object(after,output); output["images"]=self.output_images
        output["costumes"]=[]
        for n in range(4):
            base=0x426c+n*0x740; sprites=[]
            for j in range(20):
                image=list(struct.unpack_from(">8I",after,base+0x264+j*0x2c))
                if image[0]!=FRONT+0x468: raise AssertionError("Foreign costume image binding")
                sprites.append([1,self.costume_texture(image[1]),*image[2:]])
            output["costumes"].append({"tail":[struct.unpack_from(">"+kind,after,base+at)[0] for at,kind in TAIL_FIELDS],
                                        "sprites":sprites})
        output["portraits"]=[after[0x8ac+n*0x8f0+0x8ed] for n in range(4)]
        self.output_extra=output
        if bytes(self.cpu.mem_read(RULES-16,144))!=self.rules_guard: raise AssertionError("Character selection changed rules/guards")

    def extra_writes(self,operation):
        allowed=super().extra_writes(operation)
        for n in range(4):
            base=0x426c+n*0x740
            for at,length in ((0x44,4),(0x739,2),(0x724,20),(0x73c,4)):
                allowed.update(range(base+at,base+at+length))
            for j in range(20): allowed.update(range(base+0x264+j*0x2c+8,base+0x264+j*0x2c+32))
            allowed.add(0x8ac+n*0x8f0+0x8ed)
        return allowed

    def invoke(self,operation,player):
        state=self.selection_state
        rules=bytes(v for row in state["costume_rules"] for v in row)+bytes(2)+struct.pack(">11I",*state["available"])
        self.rules_guard=b"\x93"*12+struct.pack(">I",GLOBAL)+rules+b"\x39"*16
        self.cpu.mem_write(RULES-16,self.rules_guard)
        self.costume_sizing=False; op=self.character_operation
        if op<5: args=(QUICK+0x426c+player*0x740,)
        elif op<7: args=(QUICK+0x8ac+player*0x8f0,player,0,1)
        else: args=(QUICK,player)
        return self.machine.call(ORDER[op],*args) or 0

    def hook(self,cpu,pc,size,user):
        if pc in (0x8002103c,0x8002195c): return  # Both original handlers now execute.
        if pc==0x80010254:
            address=self.reg(3)-QUICK; self.costume_sizing=False
            for n in range(4):
                offset=address-0x426c-n*0x740-0x264
                if offset>=0 and offset<20*0x2c and offset%0x2c==0: self.costume_sizing=True
        elif pc in (0x800b42a4,0x800b425c) and self.costume_sizing:
            texture=self.reg(3)-10
            if texture not in range(22) or self.reg(4)!=FRONT+0x468: raise AssertionError("Unexpected costume dimensions")
            value=self.selection_state["dimensions"][texture][int(pc==0x800b425c)]
            self.effects.append([20 if pc==0x800b425c else 19,texture,value]); self.finish(value)
        else: super().hook(cpu,pc,size,user)

    def call(self,operation,player,state):
        self.character_operation=operation
        data,result,effects=super().call(0,player,state)
        return data+pack(self.output_extra)[4488:],result,effects


class NativeCharacters:
    def __init__(self,executable):
        self.process=subprocess.Popen([str(executable),"--serve-quick-characters"],stdin=subprocess.PIPE,stdout=subprocess.PIPE,
                                      stderr=subprocess.PIPE,creationflags=getattr(subprocess,"CREATE_NO_WINDOW",0))
    def call(self,op,player,data):
        self.process.stdin.write(struct.pack(">2I",op,player)+data); self.process.stdin.flush()
        response=self.process.stdout.read(STATE_BYTES+12)
        if len(response)!=STATE_BYTES+12: raise RuntimeError("Incomplete character response")
        status,result,count=struct.unpack_from(">3I",response); raw=self.process.stdout.read(count*12)
        if len(raw)!=count*12: raise RuntimeError("Incomplete character effects")
        return status,response[12:],result,[list(e) for e in struct.iter_unpack(">3I",raw)]
    def close(self):
        self.process.stdin.close(); self.process.wait(timeout=5)
        if self.process.returncode: raise RuntimeError(f"Native characters exited {self.process.returncode}")


def main():
    parser=argparse.ArgumentParser(description=__doc__); parser.add_argument("--native-exe",type=Path,required=True)
    args=parser.parse_args(); report_path=ROOT/"build/pc/quick-character-verification.json"; begin_report(report_path)
    executable,_,sha256=validate_native_build(args.native_exe); dol=Dol(ROOT/"baserom.dol"); snapshot=QuickInitTrace()
    default,all_costumes,full_available=original_rules(dol)
    original=CharacterTrace(dol,snapshot); native=NativeCharacters(executable); rng=random.Random(0xFE2103C)
    counts=[0]*12; effect_count=0; digest=hashlib.sha256(); destinations={}; sound_counts={}; masks=set()

    def fixture(unlocked=True):
        front=bytearray(rng.randbytes(0x600)); front[0x5be]=1; struct.pack_into(">I",front,0x5d0,0)
        saved=bytearray(rng.randbytes(24))
        for n in range(4): front[0x56b+n*0x17]=n%2; saved[n*6]=n%2
        match={"mode":0,"types":[0,1,2,2],"teams":[0,1,2,3],"suffix":snapshot.initial_quick[0xaa],"popup":0,
               "saved":bytes(saved),"columns":[0,1,2,3],"rows":[1]*4,"frontend":bytes(front),"connected":[1]*4,
               "pressed":[0]*4,"update_result":11}
        rules=all_costumes if unlocked else default
        state={"match":match,"current":[5,10,15,20],"per_player":1,"widget_results":[11]*4,
               "controls":[control_fields(snapshot.initial_quick,o) for o in original.offsets],"images":[],
               "costume_rules":[list(rules[n*6:n*6+6]) for n in range(11)],
               "available":list(full_available if unlocked else struct.unpack_from(">11I",default,0x44)),
               "costumes":[],"portraits":[],"dimensions":[[snapshot.fe_textures[name]["width"],snapshot.fe_textures[name]["height"]]
                                                          for name in snapshot.fe_labels]}
        for n in range(4):
            fields=list(struct.unpack_from(">8I",snapshot.initial_quick,0x1cc+n*0xa0+0x74))
            state["images"].append([1,fields[1]-28,*fields[2:]])
            base=0x426c+n*0x740; sprites=[]
            for j in range(20):
                fields=list(struct.unpack_from(">8I",snapshot.initial_quick,base+0x264+j*0x2c))
                sprites.append([1,fields[1]-10,*fields[2:]])
            state["costumes"].append({"tail":[struct.unpack_from(">"+kind,snapshot.initial_quick,base+at)[0] for at,kind in TAIL_FIELDS],
                                        "sprites":sprites})
            state["portraits"].append(snapshot.initial_quick[0x8ac+n*0x8f0+0x8ed])
        sync_images(state); return state

    def set_character(state,slot,character):
        front=bytearray(state["match"]["frontend"]); front[0x56b+slot*0x17]=character; state["match"]["frontend"]=bytes(front)

    def compare(op,state,player=0):
        nonlocal effect_count
        before=pack(state); expected,expected_result,expected_effects=original.call(op,player,state)
        status,actual,result,effects=native.call(op,player,before)
        if status or (actual,result,effects)!=(expected,expected_result,expected_effects):
            differences=[{"offset":n,"expected":e,"actual":a} for n,(e,a) in enumerate(zip(expected,actual)) if e!=a]
            (report_path.parent/"quick-character-failure.json").write_text(json.dumps({"operation":ORDER[op],"player":player,
                "input_hex":before.hex(),"differences":differences[:80],"expected_result":expected_result,"result":result,
                "expected_effects":expected_effects,"effects":effects,"status":status},indent=2)+"\n")
            raise AssertionError("Quick character mismatch; see quick-character-failure.json")
        counts[op]+=1; effect_count+=len(effects)
        if op>=9: destinations[str(result)]=destinations.get(str(result),0)+1
        for e in effects:
            if e[0]==14: raise AssertionError("A character/costume boundary was still used")
            if e[0]==5: sound_counts[str(e[1])]=sound_counts.get(str(e[1]),0)+1
        digest.update(struct.pack(">2I",op,player)+before+actual+struct.pack(">I",result))
        for e in effects: digest.update(struct.pack(">3I",*e))
        return unpack(actual)

    try:
        # Every nonempty eleven-character unlock mask; the original loops run.
        for mask,forward in itertools.product(range(1,2048),(False,True)):
            state=fixture(); state["available"]=[rng.choice((1,2,0xffffffff)) if mask&(1<<n) else 0 for n in range(11)]
            slot=mask%4; set_character(state,slot,(mask//4)%11); masks.add(mask); compare(6 if forward else 5,state,slot)
        for slot,start,target,restricted,forward in itertools.product(range(4),range(11),range(11),(False,True),(False,True)):
            if restricted and target in (8,9) and slot==0: continue  # Original cannot terminate.
            state=fixture(); state["available"]=[int(n==target) for n in range(11)]; set_character(state,slot,start)
            front=bytearray(state["match"]["frontend"]); front[0x5be]=0 if restricted else 1
            if slot and restricted: front[0x56b]=0
            state["match"]["frontend"]=bytes(front); compare(6 if forward else 5,state,slot)
        print("Quick character loops: all 2,047 unlock masks and single-target scans passed",flush=True)
        # Internal widget ownership is intentionally independent of its slot in
        # the screen. All index/count combinations preserve the original quirks.
        for slot,owner,character,count,index in itertools.product(range(4),range(4),range(11),range(6),range(5)):
            state=fixture(); set_character(state,owner,character); state["costumes"][slot]["tail"][:3]=[owner,255,index]
            state["costume_rules"][character]=[rng.randrange(256) for _ in range(5)]+[count]
            for op in (1,2,3,4):
                if op==1 and not count and not index: continue
                compare(op,state,slot)
        for slot,trial in itertools.product(range(4),range(32)):
            state=fixture(); state["costumes"][slot]["tail"]=[trial%4,255,trial%5,rng.getrandbits(32),rng.getrandbits(32),
                                                              0x3f800000,0xbf800000,0x3f000000,rng.getrandbits(32)]
            for image in state["costumes"][slot]["sprites"]:
                image[1]=rng.randrange(22)
                image[2:]=[struct.unpack(">I",struct.pack(">f",rng.uniform(-2,2)))[0] for _ in range(6)]
            compare(0,state,slot)
        print("Quick costume helpers and complete 20-sprite reset passed",flush=True)
        for player,column,character,pressed,unlocked in itertools.product(range(4),range(4),range(11),(0,128,256,384),(False,True)):
            state=fixture(unlocked); set_character(state,column,character); state["match"]["columns"][player]=column
            state["match"]["pressed"][player]=pressed; state["costumes"][column]["tail"][2]=rng.randrange(5)
            compare(7,state,player)
        for player,column,owner,count,index,pressed in itertools.product(range(4),range(4),range(4),range(6),range(5),(0,128,256,384)):
            state=fixture(); state["match"]["columns"][player]=column; state["match"]["pressed"][player]=pressed
            state["costumes"][column]["tail"][:3]=[owner,255,index]
            for row in state["costume_rules"]: row[5]=count
            compare(8,state,player)
        for player,current,pressed in itertools.product(range(4),range(52),(0,128,256,384)):
            state=fixture(); state["current"][player]=current if current<51 else 0xffffffff
            state["match"]["columns"][player]=rng.randrange(4); state["match"]["pressed"][player]=pressed
            compare(9,state,player)
        stateful_steps=512; state=fixture()
        for trial in range(stateful_steps):
            state["match"]["connected"]=[rng.choice((0,1,2)) for _ in range(4)]
            state["match"]["pressed"]=[rng.randrange(512) for _ in range(4)]; state["per_player"]=trial%2
            state=compare(10 if trial%3==0 else 11,state)
        for tournament,player,popup in itertools.product((0,1),range(4),range(8)):
            state=fixture(); front=bytearray(state["match"]["frontend"]); struct.pack_into(">I",front,0x5d0,tournament)
            state["match"]["frontend"]=bytes(front); state["match"]["popup"]=popup; state["match"]["pressed"][player]=2 if popup else 1
            compare(11,state)
        rejected=[]; good=pack(fixture())
        for at,value in ((4600,4),(4604,256),(4608,5),(4620,0x7fc00000),(4636,0),(4640,22),
                         (4644,0x7f800000),(7304,256),(7320,0),(7324,4097)):
            bad=bytearray(good); struct.pack_into(">I",bad,at,value); rejected.append((0,0,bytes(bad)))
        for at,value in ((4537,6),(4598,1),(100+0x56b,11)):
            bad=bytearray(good); bad[at]=value; rejected.append((0,0,bytes(bad)))
        rejected += [(12,0,good),(0,4,good)]
        state=fixture(); state["available"]=[0]*11; rejected.append((6,0,pack(state)))
        state=fixture(); state["available"]=[int(n in (8,9)) for n in range(11)]
        front=bytearray(state["match"]["frontend"]); front[0x5be]=0; state["match"]["frontend"]=bytes(front)
        rejected.append((7,0,pack({**state,"match":{**state["match"],"pressed":[128,0,0,0]}})))
        state=fixture(); front=bytearray(state["match"]["frontend"]); front[0x56b]=8; front[0x5be]=0
        state["match"]["frontend"]=bytes(front); rejected.append((5,1,pack(state)))
        state=fixture(); state["costume_rules"][0][5]=0; rejected.append((1,0,pack(state)))
        for op,player,data in rejected:
            status,echoed,result,effects=native.call(op,player,data)
            if (status,echoed,result,effects)!=(1,data,0,[]): raise AssertionError("Malformed/unreachable request not atomically rejected")
    finally: native.close()
    if not {"4","11","12","16"}.issubset(destinations): raise AssertionError("Missing integrated character destinations")
    sources=["tools/verify_quick_characters.py","tools/verify_quick_widgets.py","tools/verify_quick_selection.py",
             "tools/verify_quick_match.py","tools/trace_quick_match.py","tools/trace_frontend.py","tools/trace_fonts.py",
             "tools/trace_gmf.py","tools/analyze_startup.py","tools/ppc_harness.py","tools/native_pc.py","tools/dol.py"]
    report={"status":"passed","dol_sha1":dol.sha1,"executable_sha256":sha256,
            "source_sha256":{p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in sources},
            "data":{"path":"GFX/FE/FE.gmf","sha256":hashlib.sha256((ROOT/"game/assets/files/GFX/FE/FE.gmf").read_bytes()).hexdigest()},
            "functions":{name:hex(address) for name,(address,_) in FUNCTIONS.items()},"calls_compared":dict(zip(ORDER,counts)),
            "total_calls":sum(counts),"boundary_effects_compared":effect_count,"stateful_steps":stateful_steps,
            "unlock_masks":len(masks),"costume_sprites_per_control":20,"destination_counts":destinations,"sound_counts":sound_counts,
            "malformed_or_unreachable_cases_rejected":len(rejected),"comparison_sha256":digest.hexdigest(),
            "original_default_rules_sha256":hashlib.sha256(default[:112]).hexdigest(),
            "original_full_costumes_sha256":hashlib.sha256(all_costumes[:66]).hexdigest(),
            "initial_object_sha256":hashlib.sha256(snapshot.initial_quick).hexdigest(),
            "scope":"Native character/costume handlers, cycling/apply/reset/update flag, all 20 reset sprites, dispatch and integrated update/process. Original bodies and image sizing execute with read-only rules/asset dimension boundaries. Legacy APIs retain their older boundaries. Linked animation, full Quick selection rendering/entry, save loading, hardware inputs, audio, match loading and gameplay remain pending."}
    report_path.write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8"); print(json.dumps(report,indent=2))


if __name__=="__main__": main()
