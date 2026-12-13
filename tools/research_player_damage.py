"""Recover damage constants, reaction bindings and transition outcomes from GTJE5L."""
import hashlib
import json
import struct
from pathlib import Path
from dol import Dol
from ppc_harness import PowerPCMachine, ROOT
from verify_player_motion import initialize_states, ANIM, OWNER
from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import UC_PPC_REG_PC

EXTERNAL_EFFECT_CALLS=(0x80038ff4,0x80039014,0x80039050,0x80039074,0x8003908c,
    0x800390b4,0x800390d0,0x8003915c,0x80039190,0x80039198,0x800391b0,
    0x800391b8,0x800391f0,0x800392bc,0x800392e0,0x800392e8,0x80039300,0x80039364,
    0x80039388,0x800393a0,0x800393a8,0x800393c0,0x800393c8,0x800393f8,
    0x80039400,0x8003943c,0x80039480)

def setup_external(machine):
    cpu=machine.cpu
    cpu.mem_write(0x801a5b44,struct.pack('>I',0x81000000))
    cpu.mem_write(ANIM+0x834,struct.pack('>I',OWNER))
    cpu.mem_write(ANIM+0x84c,struct.pack('>I',0x81330000))
    cpu.mem_write(OWNER+0x8770,struct.pack('>I',OWNER))
    cpu.mem_write(OWNER+0x87ac,b'\x63')
    cpu.mem_write(OWNER+0x87ae,b'\x63')
    def skip(uc,address,size,user):uc.reg_write(UC_PPC_REG_PC,address+4)
    return [cpu.hook_add(UC_HOOK_CODE,skip,begin=a,end=a) for a in EXTERNAL_EFFECT_CALLS]

def recover():
    dol=Dol(ROOT/'baserom.dol')
    machine=PowerPCMachine(dol,{'external':(0x80038ebc,'gpr')})
    cpu=machine.cpu;initialize_states(cpu)
    handles=setup_external(machine)
    constants={hex(a):struct.unpack('>f',dol.read(a,4))[0] for a in
        (0x800f4930,0x800f4948,0x800f49a8,0x800f49ac,0x800f4990,
         0x800f4994,0x800f4998,0x800f499c,0x800f4038)}
    reactions=[]
    for index in range(11):
        values=struct.unpack('>6fI',dol.read(0x8017e3e0+index*28,28))
        reactions.append({'id':index,'force':values[:3],'friction':values[3:6],'input_bit':values[6]})
    states=[]
    for state in range(76):
        data=bytes(cpu.mem_read(0x8017d03c+state*14,14))
        start=struct.unpack_from('>H',data,6)[0]
        rows=bytes(cpu.mem_read(0x8017f53e+start*6,data[4]*6))
        states.append({'state':state,'flags':struct.unpack_from('>H',data)[0],
            'next':data[8],'clip':data[9],
            'rows':[list(rows[i:i+6]) for i in range(0,len(rows),6)]})
    transitions=[]
    for state in (0,1,2,7,8,9,12,13,14,15,20,21,22,23,24,29,71):
        cpu.mem_write(ANIM+0x7e04,bytes((state,)))
        outcomes={}
        for bit in (0,1,5,14):
            cpu.mem_write(ANIM+0x7df4,struct.pack('>I',1<<bit))
            try:outcomes[str(bit)]=machine.call('external',ANIM,255)
            except RuntimeError as error:raise RuntimeError(f'state={state},bit={bit}: {error}') from error
        transitions.append({'state':state,'by_input_bit':outcomes})
    return {'status':'recovered','dol_sha1':hashlib.sha1((ROOT/'baserom.dol').read_bytes()).hexdigest(),
        'constants':constants,'character_base_stats':[list(dol.read(0x8017d468+i*0xd8,10)) for i in range(2)],
        'reactions':reactions,'states':states,'transitions':transitions,
        'external_table':[list(dol.read(0x8017cc40+i*6,6)) for i in range(24)],
        'external_effect_call_hooks':[hex(a) for a in EXTERNAL_EFFECT_CALLS]}

def main():
    report=recover();out=ROOT/'build/research/player-damage-original.json'
    out.parent.mkdir(parents=True,exist_ok=True);out.write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({'status':report['status'],'constants':report['constants'],'transitions':report['transitions'],'report':str(out)}))

if __name__=='__main__':main()
