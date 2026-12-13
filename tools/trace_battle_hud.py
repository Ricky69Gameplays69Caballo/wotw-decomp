"""Capture the original four-player Quick Game HUD's interface draw submissions."""
import json
import math
import struct
from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import UC_PPC_REG_0,UC_PPC_REG_LR,UC_PPC_REG_PC,UC_PPC_REG_FPR0
from dol import Dol
from ppc_harness import ROOT,PowerPCMachine
from verify_player_motion import fpr
from trace_gmf import trace_reader

GLOBAL,FRONT,OSD=0x81000000,0x81100000,0x81200000

class HudTrace:
    def __init__(self,arena_container='KITCHEN'):
        self.dol=Dol(ROOT/'baserom.dol')
        self.arena_container=arena_container
        self.catalog=[];self.lookup={};self.metadata={}
        for container in ('OSD',arena_container):
            trace=trace_reader(ROOT/f'game/assets/files/GFX/OSD/{container}.gmf',self.dol)
            self.metadata[container]=trace['textures']
            for entry in trace['texture_names']:
                metadata=trace['textures'][entry['index']]
                self.lookup[(container,entry['label'])]=len(self.catalog)
                self.catalog.append(dict(container=container,**entry,**metadata))
        self.machine=PowerPCMachine(self.dol,{'reset':(0x8005f4d8,None),'head_setup':(0x8005fa34,None),
            'bars':(0x80060c4c,None),'health':(0x800612e4,None),'head':(0x8006160c,None)})
        self.cpu=self.machine.cpu;self.draws=[];self.angle=[0,1,0,0]
        self.word(0x801a5b44,GLOBAL);self.word(GLOBAL+0x518,FRONT);self.word(GLOBAL+0x514,FRONT+0x10000)
        self.cpu.hook_add(UC_HOOK_CODE,self.hook)
        self.machine.call('reset',OSD)
        self.initial=bytes(self.cpu.mem_read(OSD,0xa20))
        for i in range(7):self.word(OSD+0x98c+i*4,128)

    def word(self,a,v):self.cpu.mem_write(a,struct.pack('>I',v))
    def float(self,a,v):self.cpu.mem_write(a,struct.pack('>f',v))
    def reg(self,n):return self.cpu.reg_read(UC_PPC_REG_0+n)
    def fp(self,n):return struct.unpack('>d',struct.pack('>Q',self.cpu.reg_read(UC_PPC_REG_FPR0+n)))[0]
    def finish(self,value=0):
        self.cpu.reg_write(UC_PPC_REG_0+3,value);self.cpu.reg_write(UC_PPC_REG_PC,self.cpu.reg_read(UC_PPC_REG_LR))
    def hook(self,cpu,address,size,user):
        if address==0x800b6c24:
            label=bytes(cpu.mem_read(self.reg(4),4)).decode('ascii')
            container='OSD' if self.reg(3)==GLOBAL+0x210 else self.arena_container
            if (container,label) not in self.lookup:raise AssertionError(f'Unknown HUD shader {container,label}; caller={cpu.reg_read(UC_PPC_REG_LR):#x}, name={self.reg(4):#x}')
            self.finish(self.lookup[(container,label)])
        elif address==0x80082874:
            cpu.mem_write(self.reg(3),bytes((self.reg(4)&255,))*self.reg(5))
            self.finish(self.reg(3))
        elif address==0x800825f8:
            if bytes(cpu.mem_read(self.reg(4),6))!=b'%s%dN\0':raise AssertionError('Unexpected HUD name format')
            prefix=bytes(cpu.mem_read(self.reg(5),2)).decode('ascii');label=f'{prefix}{self.reg(6)}N'.encode('ascii')
            cpu.mem_write(self.reg(3),label+b'\0');self.finish(len(label))
        elif address==0x80029ff0:self.finish(0) # TIME_GetElapsedGameTime
        elif address==0x800814ec:fpr(cpu,1,math.sin(self.fp(1)));self.finish()
        elif address==0x800813ec:fpr(cpu,1,math.cos(self.fp(1)));self.finish()
        elif address==0x800b41fc:self.angle=[self.fp(i) for i in range(1,5)];self.finish()
        elif address in (0x800b44ec,0x800b42ec):
            crop=None
            if address==0x800b44ec:shader=self.reg(4);color=self.reg(5)
            else:
                descriptor=bytes(cpu.mem_read(self.reg(3),24));shader=struct.unpack_from('>H',descriptor,4)[0]
                crop=list(struct.unpack_from('>4H',descriptor,6));color=self.reg(4)
            if shader>=len(self.catalog):raise AssertionError(f'Invalid captured HUD shader {shader}')
            self.draws.append(dict(texture=shader,label=self.catalog[shader]['label'],container=self.catalog[shader]['container'],
                xy=[self.fp(i) for i in range(1,5)],color=list(struct.unpack('>4I',cpu.mem_read(color,16))) if color else [128]*4,crop=crop,angle=self.angle))
            self.finish()

    def render(self,slot,character=0,health=100,meter=0,active=False,ticks=900,phase=0,display_health=None):
        owner=GLOBAL+0x520+slot*0xb400
        self.cpu.mem_write(owner+0xb380,bytes((slot,slot,slot,character,0,slot,slot)))
        self.word(OSD+0x9ec+slot*4,owner)
        for off,value in ((0x87e8,health if display_health is None else display_health),(0x87e0,health),(0x87d4,meter)):self.float(owner+off,value)
        self.cpu.mem_write(OSD+0x2c,bytes((phase,)))
        self.word(owner+0x87d8,int(active));self.cpu.mem_write(owner+0x87dc,struct.pack('>H',ticks))
        self.machine.call('head_setup',OSD,slot,character,slot)
        self.draws=[]
        for method in ('health','bars','head'):self.machine.call(method,OSD,slot)
        return list(self.draws)

def main():
    trace=HudTrace()
    data=dict(dol_sha1=trace.dol.sha1,catalog=trace.catalog,slots=[trace.render(i,i%2) for i in range(4)])
    path=ROOT/'build/research/battle-hud-original.json';path.write_text(json.dumps(data,indent=2)+'\n')
    for slot,draws in enumerate(data['slots']):print(slot,[(d['label'],[round(v,4) for v in d['xy']],d['crop'],d['color']) for d in draws])

if __name__=='__main__':main()
