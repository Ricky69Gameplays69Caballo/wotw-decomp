"""Compare normal Tom/Jerry ground-punch chains against original PPC code."""
import argparse
import hashlib
import json
import re
import struct
import tempfile
from pathlib import Path
from unicorn.ppc_const import UC_PPC_REG_8, UC_PPC_REG_23, UC_PPC_REG_24, UC_PPC_REG_27, UC_PPC_REG_29, UC_PPC_REG_31
from dol import Dol
from native_pc import validate_native_build
from ppc_harness import ROOT, PowerPCMachine, begin_report
from verify_player_motion import ANIM,OWNER,TABLE,bounded,f32,initialize_states,original_frame,reset_registers
from verify_textures import run,read_png


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--native-exe',type=Path,required=True)
    args=p.parse_args()
    report_path=ROOT/'build/pc/player-punch-verification.json'
    begin_report(report_path)
    native,_,sha=validate_native_build(args.native_exe)
    root=ROOT/'game/assets/files'
    dol=Dol(ROOT/'baserom.dol')
    machine=PowerPCMachine(dol,{'state':(0x800394bc,'gpr'),'attack_type':(0x80036a24,None),'kicking':(0x80036a04,'gpr')})
    cpu=machine.cpu;initialize_states(cpu)
    info=0x81330000
    cpu.mem_write(ANIM+0x834,struct.pack('>I',OWNER))
    cpu.mem_write(ANIM+0x84c,struct.pack('>I',info))
    cpu.mem_write(OWNER+0xb3ec,b'\0') # Normal mode; berserk has another timing rule.
    bindings={}
    for s in (0,1,2):
        record=bytes(cpu.mem_read(TABLE+s*14,14))
        if (record[9],record[8])!=(s,9):raise AssertionError('Punch clip/default binding differs')
        offset=struct.unpack_from('>H',record,6)[0]
        rows=bytes(cpu.mem_read(0x8017f53e+offset*6,record[4]*6))
        bindings[s]={'clip':record[9],'next':record[8],'rows':[list(rows[i:i+6]) for i in range(0,len(rows),6) if rows[i]==3]}
        cpu.mem_write(ANIM+0x7e04,bytes((s,)))
        machine.call('attack_type',ANIM)
        if cpu.mem_read(ANIM+0x92c,1)[0]!=s or machine.call('kicking',ANIM)!=0:
            raise AssertionError('Selected original action is not a punch')
    starts=[list(dol.read(0x8017f4d0+c*10,2)) for c in (0,1)]
    if starts!=[[4,4],[4,4]] or struct.unpack('>f',dol.read(0x800f3f88,4))[0]!=7:
        raise AssertionError('Original Tom/Jerry combo windows changed')

    def candidate(state,frame,locked,frames=20):
        return json.loads(run(native,'--player-punch-case',state,format(frame,'.9g'),int(locked),frames))

    transitions=0
    for character in (0,1):
        cpu.mem_write(info+3,bytes((character,)))
        for state in (0,1,2,7,8,9,15):
            for frame in (0,3.5,4,4.5,10.5,11,11.5,20):
                for locked in (False,True):
                    cpu.mem_write(ANIM+0x7e04,bytes((state,)))
                    cpu.mem_write(ANIM+0x7dec,struct.pack('>f',frame))
                    cpu.mem_write(ANIM+0x7dfc,struct.pack('>I',0x8000 if locked else 0))
                    reset_registers(cpu);cpu.reg_write(UC_PPC_REG_31,ANIM)
                    cpu.reg_write(UC_PPC_REG_23,0);cpu.reg_write(UC_PPC_REG_24,8)
                    bounded(cpu,0x80038b68,(0x80038bc4,))
                    mask=cpu.reg_read(UC_PPC_REG_24)
                    expected=machine.call('state',ANIM,0,0,mask,255)
                    expected_lock=bool(struct.unpack('>I',cpu.mem_read(ANIM+0x7dfc,4))[0]&0x8000)
                    actual=candidate(state,frame,locked)
                    if (actual['next'],actual['locked'])!=(expected,expected_lock):
                        raise AssertionError(f'Punch predicate/filter mismatch: {character,state,frame,locked}: {actual}, {(expected,expected_lock)}')
                    transitions+=1

    resets=0
    for state in (0,1,2,9):
        reset_registers(cpu);cpu.reg_write(UC_PPC_REG_31,ANIM);cpu.reg_write(UC_PPC_REG_29,state)
        cpu.reg_write(UC_PPC_REG_27,info)
        cpu.reg_write(UC_PPC_REG_8,TABLE+state*14)
        cpu.mem_write(ANIM+0x7dfc,struct.pack('>I',0x8000))
        bounded(cpu,0x80035b5c,(0x80035b98,))
        if struct.unpack('>I',cpu.mem_read(ANIM+0x7dfc,4))[0]&0x8000:
            raise AssertionError('Original new animation does not clear combo lock')
        resets+=1

    clocks=0
    lengths={}
    for c in json.loads(run(native,'--character-animations',root))['characters']:
        lengths[c['name']]={str(s):next(x['source_frames'] for x in c['clips'] if x['id']==s) for s in (0,1,2)}
        for state in (0,1,2):
            frames=lengths[c['name']][str(state)]
            value=0.0
            for i in range(frames*2+3):
                expected=original_frame(cpu,state,value,frames,0)
                actual=f32(candidate(state,value,False,frames)['frame_next'])
                if actual!=expected:raise AssertionError('Original punch clock differs')
                value=expected;clocks+=1
            for value in (f32(frames-.600001),f32(frames-.6),frames-.5,frames):
                expected=original_frame(cpu,state,value,frames,0)
                if f32(candidate(state,value,False,frames)['frame_next'])!=expected:
                    raise AssertionError('Original punch end boundary differs')
                clocks+=1

    output=run(native,'--player-punch-test',root)
    match=re.search(r'checks passed: (\d+)',output)
    if not match or int(match.group(1))<127:raise AssertionError('Native punch integration incomplete')
    windows={}
    for command in ('--player-punch-window-test','--player-jerry-punch-window-test','--quick-punch-window-test'):
        png=ROOT/'build/research'/(command[2:]+'.png')
        windows[command]=run(native,command,root,png).strip()
        if 'three-punch combo routing passed' not in windows[command] or read_png(png)[:2]!=(1180,650):
            raise AssertionError('Native Y combo Windows route failed')
    rejected=0
    valid=['0','0','0','13']
    for i,bad in ((0,'3'),(0,'-1'),(0,'+0'),(0,'4294967296'),(1,'nan'),(1,'inf'),(1,'-1'),(1,'513'),(2,'2'),(2,'-1'),(3,'0'),(3,'513'),(3,'1x')):
        values=valid.copy();values[i]=bad
        run(native,'--player-punch-case',*values,expected_code=25);rejected+=1
    run(native,'--player-punch-case',expected_code=25);rejected+=1
    with tempfile.TemporaryDirectory(prefix='wotw-punch-') as folder:
        for bad in ('-1,0','2,0','0,nan','0,-1','0,3.01','0,1,7'):
            run(native,'--export-player-punch',root,bad,Path(folder)/'bad.png',expected_code=25);rejected+=1
    sources=['tools/verify_player_punch.py','tools/verify_player_motion.py','tools/ppc_harness.py',
             'port/player_motion.cpp','port/player_motion.h','port/kitchen_map.cpp','port/kitchen_map.h',
             'port/texture_window.cpp','port/gmf_textures.h','port/frontend.cpp','port/core_host.cpp','port/quick_screen.cpp']
    assets=['GFX/KITCHEN/kitchen_map.bin','GFX/KITCHEN/KITCHEN.gmf','GFX/KITCHEN/healthy.gmf']
    assets+=['GFX/CAST/'+p+s for p in ('TOM/tom','JERRY/JERRY') for s in ('.GCD','.wcm','.wca','.wcb')]
    report={'status':'passed','dol_sha1':dol.sha1,'executable_sha256':sha,'bindings':bindings,'characters':lengths,
            'transition_cases':transitions,'lock_reset_cases':resets,'clock_cases':clocks,'control_checks':int(match.group(1)),
            'window_verified':True,'windows':windows,'malformed_cases_rejected':rejected,
            'source_sha256':{p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in sources},
            'assets':{p:hashlib.sha256((root/p).read_bytes()).hexdigest() for p in assets},
            'scope':'Normal unarmed Tom/Jerry ground punches: original states/clips/attack type, predicate-7 combo timing, failed-tap input lock, new-animation lock clear and source clocks. Native Y input, three-hit chains and Win32/Quick Game routing. Hardware input filtering beyond the combo lock, berserk/carried variants, air attacks, target selection, hit detection, damage, knockback and audio remain pending.'}
    report_path.write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    print(f'Player punches passed: {transitions} original transitions/locks, {resets} resets, {clocks} clocks, {match.group(1)} native checks and three Win32 routes.')


if __name__=='__main__':main()
