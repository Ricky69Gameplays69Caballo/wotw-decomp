"""Verify native Quick mode/type/team/value handlers against the original DOL."""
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
from ppc_harness import ROOT, begin_report
from trace_quick_match import QuickInitTrace, QUICK
from verify_quick_match import INPUT, FRONT
from verify_quick_selection import SelectionTrace, control_fields, pack as pack_selection, unpack as unpack_selection

FUNCTIONS = {"mode":(0x80020bb4,None),"type":(0x80021178,None),"team":(0x80021604,None),
             "field_564":(0x80021850,None),"images":(0x8001fc80,None),"dispatch":(0x80020978,"gpr"),
             "update":(0x8001facc,"gpr"),"process":(0x8001ea6c,"gpr")}
ORDER = list(FUNCTIONS)
STATE_BYTES = 4488


def pack(state):
    return pack_selection(state) + b"".join(struct.pack(">8I",*i) for i in state["images"])


def unpack(data):
    state=unpack_selection(data[:4360]); state["images"]=[list(struct.unpack_from(">8I",data,4360+n*32)) for n in range(4)]
    return state


def sync_images(state):
    for n,image in enumerate(state["images"]):
        state["controls"][n][6]=image[2]>>16
        state["controls"][n][7]=(image[5]>>8)&255


class WidgetTrace(SelectionTrace):
    def __init__(self,dol,snapshot):
        super().__init__(dol,snapshot)
        self.machine.functions.update(FUNCTIONS)
        self.machine.symbols.update({n:v[0] for n,v in FUNCTIONS.items()})
        self.widget_operation=0; self.image_slot=0

    def prepare_object(self,data,state):
        for n,image in enumerate(state["images"]):
            struct.pack_into(">8I",data,0x1cc+n*0xa0+0x74,FRONT+0x468,28+image[1],*image[2:])

    def extract_object(self,after,output):
        self.output_images=[]
        for n in range(4):
            image=list(struct.unpack_from(">8I",after,0x1cc+n*0xa0+0x74))
            if image[0]!=FRONT+0x468 or not 28<=image[1]<=31: raise AssertionError("Foreign Quick team image binding")
            self.output_images.append([1,image[1]-28,*image[2:]])

    def extra_writes(self,operation):
        allowed=set()
        for n in range(4):
            allowed.update(range(0x1cc+n*0xa0+0x74,0x1cc+n*0xa0+0x8c))
            for at in (0x2f28,0x3398,0x2f26,0x3396): allowed.add(at+n*0x90)
        return allowed

    def invoke(self,operation,player):
        return self.machine.call(ORDER[self.widget_operation],QUICK,player) or 0

    def hook(self,cpu,pc,size,user):
        if pc in (0x80020978,0x8001facc): return  # Execute both original bodies.
        if pc==0x8000650c:
            player,key=self.reg(5),self.reg(4)
            if self.reg(3)!=INPUT or player>=4 or key>=9: raise AssertionError("Unexpected widget key query")
            self.effects.append([4,player,key]); self.finish(bool(self.state["pressed"][player]&(1<<key)))
        elif pc in (0x8002103c,0x8002195c):
            if self.reg(3)!=QUICK or self.reg(4)>=4: raise AssertionError("Unexpected pending widget handler")
            self.effects.append([14,self.reg(4),int(pc==0x8002195c)]); self.finish()
        elif pc==0x80010700:
            relative=self.reg(3)-QUICK-0x1cc
            if relative<0 or relative%0xa0 or relative//0xa0>=4 or self.reg(4)!=FRONT+0x468:
                raise AssertionError("Unexpected team image initialization")
            self.image_slot=relative//0xa0  # Continue through the original initializer.
        elif pc==0x800b6c24:
            label=bytes(cpu.mem_read(self.reg(4),4)).decode("ascii")
            labels=("MPUR","MRED","MYEL","MGRE")
            if self.reg(3)!=FRONT+0x468 or label not in labels: raise AssertionError("Unexpected team texture lookup")
            team=labels.index(label); self.effects.append([15,self.image_slot,team]); self.finish(28+team)
        elif pc in (0x800b42a4,0x800b425c):
            shader=self.reg(3); team=shader-28
            if team not in range(4) or self.reg(4)!=FRONT+0x468: raise AssertionError("Unexpected team texture dimensions")
            texture=self.snapshot.fe_textures[("MPUR","MRED","MYEL","MGRE")[team]]
            value=texture["height" if pc==0x800b425c else "width"]
            if value!=(256 if pc==0x800b425c else 128): raise AssertionError("Team texture dimensions changed")
            self.effects.append([17 if pc==0x800b425c else 16,team,value]); self.finish(value)
        elif pc in (0x800b6a90,0x800b6a98):
            dimension=int(pc==0x800b6a98); value=(640,480)[dimension]
            self.effects.append([18,dimension,value]); self.finish(value)
        else:
            super().hook(cpu,pc,size,user)

    def call(self,operation,player,state):
        self.widget_operation=operation
        # The existing checker allows the integrated process's modeled fields;
        # image writes are the only extension. All output values are compared.
        data,result,effects=super().call(6,player,state)
        return data+b"".join(struct.pack(">8I",*i) for i in self.output_images),result,effects


class NativeWidgets:
    def __init__(self,executable):
        self.process=subprocess.Popen([str(executable),"--serve-quick-widgets"],stdin=subprocess.PIPE,stdout=subprocess.PIPE,
                                      stderr=subprocess.PIPE,creationflags=getattr(subprocess,"CREATE_NO_WINDOW",0))
    def call(self,operation,player,data):
        self.process.stdin.write(struct.pack(">2I",operation,player)+data); self.process.stdin.flush()
        response=self.process.stdout.read(STATE_BYTES+12)
        if len(response)!=STATE_BYTES+12: raise RuntimeError("Incomplete widget response")
        status,result,count=struct.unpack_from(">3I",response); raw=self.process.stdout.read(count*12)
        if len(raw)!=count*12: raise RuntimeError("Incomplete widget effects")
        return status,response[12:],result,[list(e) for e in struct.iter_unpack(">3I",raw)]
    def close(self):
        self.process.stdin.close(); self.process.wait(timeout=5)
        if self.process.returncode: raise RuntimeError(f"Native widgets exited {self.process.returncode}")


def main():
    parser=argparse.ArgumentParser(description=__doc__); parser.add_argument("--native-exe",type=Path,required=True)
    args=parser.parse_args(); report_path=ROOT/"build/pc/quick-widget-verification.json"; begin_report(report_path)
    executable,_,sha256=validate_native_build(args.native_exe); dol=Dol(ROOT/"baserom.dol"); snapshot=QuickInitTrace()
    original=WidgetTrace(dol,snapshot); native=NativeWidgets(executable); rng=random.Random(0xFE21178)
    counts=[0]*8; effect_count=0; digest=hashlib.sha256(); destinations={}; pending_calls={"character":0,"bottom":0}

    def fixture(mode=0):
        front=bytearray(rng.randbytes(0x600)); struct.pack_into(">I",front,0x5d0,0)
        match={"mode":mode,"types":[0,1,2,2],"teams":[0,0,1,1] if mode==2 else [0,1,2,3],
               "suffix":snapshot.initial_quick[0xaa],"popup":0,"saved":rng.randbytes(24),"columns":[0,1,2,3],
               "rows":[1]*4,"frontend":bytes(front),"connected":[1]*4,"pressed":[0]*4,"update_result":11}
        images=[]
        for n in range(4):
            fields=list(struct.unpack_from(">8I",snapshot.initial_quick,0x1cc+n*0xa0+0x74))
            images.append([1,fields[1]-28,*fields[2:]])
        state={"match":match,"current":[5,10,15,20],"per_player":1,"widget_results":[11]*4,
               "controls":[control_fields(snapshot.initial_quick,o) for o in original.offsets],"images":images}
        sync_images(state); return state

    def compare(op,state,player=0):
        nonlocal effect_count
        before=pack(state); expected,expected_result,expected_effects=original.call(op,player,state)
        status,actual,result,effects=native.call(op,player,before)
        if status or (actual,result,effects)!=(expected,expected_result,expected_effects):
            differences=[{"offset":n,"expected":e,"actual":a} for n,(e,a) in enumerate(zip(expected,actual)) if e!=a]
            (report_path.parent/"quick-widget-failure.json").write_text(json.dumps({"operation":ORDER[op],"player":player,
                "input_hex":before.hex(),"differences":differences[:80],"expected_result":expected_result,"result":result,
                "expected_effects":expected_effects,"effects":effects,"status":status},indent=2)+"\n")
            raise AssertionError("Quick widget mismatch; see quick-widget-failure.json")
        counts[op]+=1; effect_count+=len(effects)
        if op>=5: destinations[str(result)]=destinations.get(str(result),0)+1
        for e in effects:
            if e[0]==14: pending_calls[("character","bottom")[e[2]]]+=1
        digest.update(struct.pack(">2I",op,player)+before+actual+struct.pack(">I",result))
        for e in effects: digest.update(struct.pack(">3I",*e))
        return unpack(actual)

    try:
        # All actors and target columns: a player can edit another slot. Every
        # mode, key combination and connection status uses the actual handler.
        for player,column,mode,pressed,status,type_value in itertools.product(range(4),range(4),(0,1,2,3,255),
                                                                              (0,128,256,384),(0,1,2),range(7)):
            state=fixture(mode); state["match"]["columns"][player]=column; state["match"]["pressed"][player]=pressed
            state["match"]["connected"][column]=status; state["match"]["types"][column]=type_value
            compare(1,state,player)
        print(f"Quick player-type handlers: {counts[1]} cases passed",flush=True)
        # Unusual bytes exercise signed comparisons and wrapping in the tag
        # loop, including long scans through values outside the normal enum.
        for type_value,forward in itertools.product(range(256),(False,True)):
            player=type_value%4; column=(type_value//4)%4; state=fixture(type_value%3)
            state["match"]["columns"][player]=column; state["match"]["types"][column]=type_value
            state["match"]["pressed"][player]=128 if forward else 256
            state["match"]["connected"][column]=type_value%2; compare(1,state,player)
        for player,column,mode,pressed,team in itertools.product(range(4),range(4),(0,1,2,3,255),(0,128,256,384),range(4)):
            state=fixture(mode); state["match"]["columns"][player]=column; state["match"]["pressed"][player]=pressed
            state["match"]["teams"][column]=team; compare(2,state,player)
        for mode,player,mask,pressed in itertools.product(range(3),range(4),range(16),(0,128,256,384)):
            state=fixture(mode); state["match"]["pressed"][player]=pressed
            state["match"]["connected"]=[1 if mask&(1<<n) else 0 for n in range(4)]; compare(0,state,player)
        for mode in range(256):
            state=fixture(mode); player=mode%4; state["match"]["pressed"][player]=rng.choice((128,256,384))
            state["match"]["connected"]=[rng.choice((0,1,2,0xffffffff)) for _ in range(4)]; compare(0,state,player)
        for player,column,value,pressed in itertools.product(range(4),range(4),range(256),(0,128,256,384)):
            state=fixture(); state["match"]["columns"][player]=column; state["match"]["pressed"][player]=pressed
            front=bytearray(state["match"]["frontend"]); front[0x564+column*0x17]=value; state["match"]["frontend"]=bytes(front)
            compare(3,state,player)
        for teams in itertools.product(range(4),repeat=4):
            state=fixture(); state["match"]["teams"]=list(teams)
            for image in state["images"]:
                for n in range(2,8): image[n]=struct.unpack(">I",struct.pack(">f",rng.uniform(-2,2)))[0]
            sync_images(state); compare(4,state)
        print("Quick mode/team/value/image handlers passed",flush=True)
        for player,current,pressed in itertools.product(range(4),range(52),(0,128,256,384)):
            state=fixture(player%3); state["current"][player]=current if current<51 else 0xffffffff
            state["match"]["columns"][player]=rng.randrange(4); state["match"]["pressed"][player]=pressed
            state["match"]["connected"]=[rng.choice((0,1,2)) for _ in range(4)]; compare(5,state,player)
        # Live native dispatch during update/process, with independent input on
        # all four pads, shared cursors, modal state and tournament destinations.
        stateful_steps=1024; state=fixture()
        for trial in range(stateful_steps):
            state["match"]["connected"]=[rng.choice((0,1,2)) for _ in range(4)]
            state["match"]["pressed"]=[rng.randrange(512) for _ in range(4)]
            state["per_player"]=trial%2
            state=compare(6 if trial%3==0 else 7,state)
        for tournament,player,popup in itertools.product((0,1),range(4),range(8)):
            state=fixture(); front=bytearray(state["match"]["frontend"]); struct.pack_into(">I",front,0x5d0,tournament)
            state["match"]["frontend"]=bytes(front); state["match"]["popup"]=popup
            state["match"]["pressed"][player]=2 if popup else 1; compare(7,state)
        rejected=[]; good=pack(fixture())
        for at,value in [(4360,0),(4364,4),(4368,0x7fc00000),(4384,0x7f800000),(4392,2),
                         (1692+24,0),(1692+28,0),(1672,51),(0,256),(20,4)]:
            bad=bytearray(good); struct.pack_into(">I",bad,at,value); rejected.append((0,0,bytes(bad)))
        rejected += [(8,0,good),(0,4,good)]
        for op,player,data in rejected:
            status,echoed,result,effects=native.call(op,player,data)
            if (status,echoed,result,effects)!=(1,data,0,[]): raise AssertionError("Malformed widget request not atomically rejected")
    finally:
        native.close()
    if not {"4","11","12","16"}.issubset(destinations): raise AssertionError("Missing widget destination coverage")
    if not all(pending_calls.values()): raise AssertionError("Missing pending handler boundary coverage")
    sources=["tools/verify_quick_widgets.py","tools/verify_quick_selection.py","tools/verify_quick_match.py",
             "tools/trace_quick_match.py","tools/trace_frontend.py","tools/trace_fonts.py","tools/trace_gmf.py",
             "tools/analyze_startup.py","tools/ppc_harness.py","tools/native_pc.py","tools/dol.py"]
    report={"status":"passed","dol_sha1":dol.sha1,"executable_sha256":sha256,
            "source_sha256":{p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in sources},
            "data":{"path":"GFX/FE/FE.gmf","sha256":hashlib.sha256((ROOT/"game/assets/files/GFX/FE/FE.gmf").read_bytes()).hexdigest()},
            "functions":{name:hex(a) for name,(a,_) in FUNCTIONS.items()},"calls_compared":dict(zip(ORDER,counts)),
            "total_calls":sum(counts),"boundary_effects_compared":effect_count,"stateful_steps":stateful_steps,
            "pending_handler_calls":pending_calls,"destination_counts":destinations,"malformed_cases_rejected":len(rejected),
            "comparison_sha256":digest.hexdigest(),"initial_object_sha256":hashlib.sha256(snapshot.initial_quick).hexdigest(),
            "scope":"Native mode/type/team/field_564 handlers, team images and dispatcher, plus integrated update/process. Original image init/sizing and widget bodies execute in the oracle. Character cycling, bottom widgets and linked-control animation remain explicit boundaries. No complete selection UI, physical controller input, audio playback, match loading or gameplay."}
    report_path.write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8"); print(json.dumps(report,indent=2))


if __name__=="__main__": main()
