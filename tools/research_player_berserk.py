"""Inspect the original berserk state table and constants, without native guesses."""
import json
import struct
from dol import Dol
from ppc_harness import ROOT, PowerPCMachine
from verify_player_motion import initialize_states, TABLE

def main():
    dol=Dol(ROOT/'baserom.dol')
    machine=PowerPCMachine(dol,{})
    initialize_states(machine.cpu)
    states=[]
    for s in range(76):
        r=bytes(machine.cpu.mem_read(TABLE+s*14,14))
        start=struct.unpack_from('>H',r,6)[0]
        rows=bytes(machine.cpu.mem_read(0x8017f53e+start*6,r[4]*6))
        rows=[list(rows[i:i+6]) for i in range(0,len(rows),6)]
        states.append(dict(state=s,flags=hex(struct.unpack_from('>H',r)[0]),clip=r[9],next=r[8],rows=rows))
    constants={hex(a):struct.unpack('>f',dol.read(a,4))[0] for a in
               (0x800f4900,0x800f4904,0x800f4908,0x800f4918,0x800f4928,0x800f492c,0x800f3f50,0x800f3ef4)}
    result=dict(dol_sha1=dol.sha1,fps=struct.unpack('>I',dol.read(0x800fc960,4))[0],states=states,constants=constants)
    path=ROOT/'build/research/player-berserk-original-tables.json'
    path.write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(dict(constants=constants,fps=result['fps'],activation_rows=[dict(state=s['state'],rows=[r for r in s['rows'] if r[2]==5]) for s in states if any(r[2]==5 for r in s['rows'])],activation=states[40]),indent=2))

if __name__=='__main__':main()
