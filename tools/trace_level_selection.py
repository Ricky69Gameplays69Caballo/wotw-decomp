"""Trace destination 16 with explicit 3D geometry/platform boundaries."""
import struct
from trace_frontend import FrontendTrace, FRONT
from trace_fonts import GLOBAL
from verify_quick_characters import original_rules
from ppc_harness import ROOT

LEVEL=0x81270000
OBJECT_BYTES=0x3f4
NAME_IDS=(160,165,163,162,164,166,161,168,171,167,170,172,169)
FUNCTIONS={"level_entry":(0x80017cf4,None),"level_next":(0x80013974,None),
           "level_previous":(0x80013c78,None),"level_process":(0x80018234,"gpr")}


class LevelTrace(FrontendTrace):
    def __init__(self):
        self.record=False
        super().__init__()
        self.machine.functions.update({"level_base":(0x80013f80,None),"level_control":(0x80012b58,None),
                                       "level_footer":(0x800112e4,None),"level_init":(0x80018038,None),**FUNCTIONS})
        self.machine.symbols.update({k:v[0] for k,v in self.machine.functions.items()})
        self.cpu.mem_write(LEVEL-16,b"\xa5"*16+bytes(OBJECT_BYTES)+b"\x5a"*16)
        self.machine.call("level_base",LEVEL)
        self.cpu.mem_write(LEVEL+0x1c,struct.pack(">I",0x80190e18))
        self.machine.call("label_ctor",LEVEL+0x20)
        self.machine.call("level_control",LEVEL+0xac)
        self.machine.call("level_footer",LEVEL+0x260)
        self.machine.call("level_init",LEVEL)
        self.initial_level=bytes(self.cpu.mem_read(LEVEL,OBJECT_BYTES))
        self.effects=[]
    def hook(self,cpu,pc,size,user):
        if pc==0x80012d44: self.finish();return # 3D geometry binding is not recovered.
        if pc==0x80012b9c:
            cpu.mem_write(LEVEL+0x25d,bytes(1))
            if self.record:self.effects.append([29,cpu.mem_read(FRONT+0x5bd,1)[0],0])
            self.finish();return # Geometry reset; only its input gate is modeled.
        if pc in (0x80013b60,0x80013e60):
            # The original scan and transition flag stores have executed.
            # The remaining geometry/sky/audio transition body is a boundary.
            if self.record:self.effects.append([30,cpu.mem_read(LEVEL+0x25e,1)[0],cpu.mem_read(LEVEL+0x25f,1)[0]])
            from unicorn.ppc_const import UC_PPC_REG_PC
            cpu.reg_write(UC_PPC_REG_PC,0x80013c58 if pc==0x80013b60 else 0x80013f60);return
        if self.record:
            if pc==0x80014408:self.effects.append([27,0,0]);self.finish();return
            if pc==0x8001598c:self.effects.append([1,self.reg(4),0]) # Execute actual frontend setter.
            elif pc in (0x8000650c,0x800065ac):
                player,key=self.reg(5),self.reg(4)
                if player>=4:raise AssertionError("Unexpected level pad owner")
                self.effects.append([4 if pc==0x8000650c else 26,player,key])
                self.finish(bool(self.state["pressed" if pc==0x8000650c else "held"][player]&(1<<key)));return
            elif pc==0x80009190:
                self.mask=self.reg(4);self.effects.append([28,self.mask,0]);self.finish();return
            elif pc==0x8007aaac:self.effects.append([5,self.reg(4),0]);self.finish();return
        super().hook(cpu,pc,size,user)


def level_rules_bytes():
    from dol import Dol
    dol=Dol(ROOT/"baserom.dol")
    default,_,_=original_rules(dol)
    codes=dol.read(0x801737b5,65)
    if codes!=b"KTtt\0HHtt\0SCtt\0SHtt\0CBtt\0BQtt\0BHtt\0SKtt\0LBtt\0WTtt\0BXtt\0MKtt\0HLtt\0":
        raise AssertionError("Original level geometry order changed")
    return b"WLV1"+struct.pack(">2I",90,13)+default[0x70:0xa4]+struct.pack(">13H",*NAME_IDS)


if __name__=="__main__":
    trace=LevelTrace()
    (ROOT/"game/assets/files/GFX/FE/level_rules.bin").write_bytes(level_rules_bytes())
    print("Original level selector initialized; default unlocks exported")
