"""Bounded original unarmed Tom/Jerry contact gates, spheres and hand sockets."""
import hashlib
import json
import struct
from pathlib import Path

from unicorn.ppc_const import UC_PPC_REG_0, UC_PPC_REG_25, UC_PPC_REG_31, UC_PPC_REG_4, UC_PPC_REG_8
from dol import Dol
from ppc_harness import ROOT, PowerPCMachine
from trace_gmf import trace_reader
from verify_player_motion import ANIM, OWNER, bounded, reset_registers

INFO, TARGET, TARGET_REFERENCE, WORLD = 0x81330000, 0x81300000, 0x81330200, 0x81330300
STATES = (0, 1, 2, 28, 29)
IDENTITY = (1,0,0,0,0,1,0,0,0,0,1,0,0,0,0,1)


def write_float(cpu, address, value):
    cpu.mem_write(address, struct.pack('>f', value))


def original_active(cpu, character, state, frame, consumed=False, disabled=False):
    cpu.mem_write(ANIM+0x834, struct.pack('>I', OWNER))
    cpu.mem_write(ANIM+0x84c, struct.pack('>I', INFO))
    cpu.mem_write(INFO+3, bytes((character,)))
    cpu.mem_write(ANIM+0x7e04, bytes((state,)))
    cpu.mem_write(ANIM+0x1c40, struct.pack('>H', int(frame)))
    cpu.mem_write(ANIM+0x7dfc, struct.pack('>I', 0x20 if consumed else 0))
    cpu.mem_write(OWNER+0xb3e0, struct.pack('>I', 0x800 if disabled else 0))
    reset_registers(cpu);cpu.reg_write(UC_PPC_REG_31, ANIM)
    bounded(cpu, 0x8003ac60, (0x8003ace4, 0x8003ad68))
    from unicorn.ppc_const import UC_PPC_REG_PC
    return cpu.reg_read(UC_PPC_REG_PC)==0x8003ace4


def original_contact(cpu, center, radius, target, target_radius):
    cpu.mem_write(ANIM+0x848, struct.pack('>I', TARGET_REFERENCE))
    cpu.mem_write(TARGET_REFERENCE, struct.pack('>I', TARGET))
    cpu.mem_write(ANIM+0x8a4, struct.pack('>3f', *center))
    write_float(cpu, ANIM+0x8bc, radius)
    cpu.mem_write(TARGET+0xb300, struct.pack('>3f', *target))
    write_float(cpu, TARGET+0xafd0, target_radius)
    reset_registers(cpu);cpu.reg_write(UC_PPC_REG_31, ANIM)
    bounded(cpu, 0x80036d34, (0x80036db4,), budget=10000)
    return bool(cpu.reg_read(UC_PPC_REG_8))


def original_bypass(cpu, previous, current, flags):
    cpu.mem_write(ANIM+0x92b, bytes((previous,)))
    cpu.mem_write(ANIM+0x92c, bytes((current,)))
    cpu.mem_write(ANIM+0x7dfc, struct.pack('>I', flags))
    reset_registers(cpu);cpu.reg_write(UC_PPC_REG_31, ANIM)
    bounded(cpu, 0x80036b88, (0x80036bd0,))
    return bool(cpu.reg_read(UC_PPC_REG_4))


def original_invulnerable(machine, state, timer, bypass=False, character=0):
    cpu=machine.cpu
    cpu.mem_write(ANIM+0x834, struct.pack('>I', OWNER))
    cpu.mem_write(ANIM+0x84c, struct.pack('>I', INFO))
    cpu.mem_write(INFO+3, bytes((character,)))
    cpu.mem_write(ANIM+0x7e04, bytes((state,)))
    write_float(cpu, ANIM+0x7de8, timer)
    return bool(machine.call('invulnerable', ANIM, int(bypass)))


def load_character(character):
    path=ROOT/'game/assets/files/GFX/CAST'/('JERRY/JERRY.GCD' if character else 'TOM/tom.GCD')
    snapshot={}
    trace_reader(path, geometry_dump=snapshot, character=True)
    cpu=snapshot['cpu']
    cpu.mem_write(ANIM+0x84c, struct.pack('>I', INFO))
    cpu.mem_write(INFO+3, bytes((character,)))
    cpu.mem_write(ANIM+0x1c94, snapshot['object'])
    cpu.mem_write(ANIM+0x960, struct.pack('>I', WORLD))
    cpu.mem_write(WORLD, struct.pack('>16f', *IDENTITY))
    cpu.mem_write(ANIM+0x964, struct.pack('>16f', *IDENTITY)*44)
    return snapshot, path


def original_socket(snapshot, joint, side, matrix):
    cpu=snapshot['cpu']
    cpu.mem_write(ANIM+0x964+joint*64, struct.pack('>16f', *matrix))
    reset_registers(cpu);cpu.reg_write(UC_PPC_REG_31, ANIM)
    # Original ten sockets: bind-point lookup, animated matrix, world matrix.
    bounded(cpu, 0x80037e3c, (0x80037ed0,), budget=10000)
    return struct.unpack('>3f', cpu.mem_read(ANIM+0x7d60+side*12, 12))


def original_side(cpu, attack, reference7, reference8):
    cpu.mem_write(ANIM+0x7e05,bytes((0,)))
    cpu.mem_write(ANIM+0x7d60,struct.pack('>3f',*attack))
    cpu.mem_write(TARGET+0x86f0,struct.pack('>3f',*reference7))
    cpu.mem_write(TARGET+0x86fc,struct.pack('>3f',*reference8))
    reset_registers(cpu);cpu.reg_write(UC_PPC_REG_31,ANIM);cpu.reg_write(UC_PPC_REG_25,TARGET+0x10000)
    bounded(cpu,0x80036de8,(0x80036e90,),budget=10000)
    bounded(cpu,0x8003726c,(0x8003727c,))
    return bool(cpu.reg_read(UC_PPC_REG_0))


def original_invulnerable_attempt(machine, target_position, state=40, timer=0):
    """Whole DoesAttackConnect return, no effects/audio/damage stubs or target damage."""
    cpu=machine.cpu
    cpu.mem_write(ANIM+0x834,struct.pack('>I',OWNER))
    cpu.mem_write(ANIM+0x84c,struct.pack('>I',INFO))
    cpu.mem_write(ANIM+0x848,struct.pack('>I',TARGET_REFERENCE))
    cpu.mem_write(TARGET_REFERENCE,struct.pack('>I',TARGET))
    cpu.mem_write(INFO,bytes((0,0,0,0)))
    cpu.mem_write(INFO+64,bytes((0,0,1,1)))
    cpu.mem_write(TARGET+0x93c+0x84c,struct.pack('>I',INFO+64))
    cpu.mem_write(TARGET+0x93c+0x7e04,bytes((state,)))
    write_float(cpu,TARGET+0x93c+0x7de8,timer)
    cpu.mem_write(ANIM+0x89c,struct.pack('>I',OWNER+0xb300))
    cpu.mem_write(OWNER+0x87ac,bytes((99,0,99)))
    write_float(cpu,TARGET+0xafd0,4.3)
    cpu.mem_write(ANIM+0x7e04,bytes((0,)))
    cpu.mem_write(ANIM+0x7e05,bytes((2,)))
    cpu.mem_write(ANIM+0x92b,bytes((111,)))
    cpu.mem_write(ANIM+0x92c,bytes((0,)))
    cpu.mem_write(ANIM+0x7dfc,bytes(4))
    cpu.mem_write(TARGET+0xb300,struct.pack('>3f',*target_position))
    write_float(cpu,OWNER+0x87d4,13)
    write_float(cpu,TARGET+0x87e0,100)
    consumed=bool(machine.call('connect',ANIM))
    if cpu.mem_read(ANIM+0x92b,1)[0]!=111 or struct.unpack('>f',cpu.mem_read(OWNER+0x87d4,4))[0]!=13 or struct.unpack('>f',cpu.mem_read(TARGET+0x87e0,4))[0]!=100:
        raise AssertionError('Invulnerable attempt changed prior-hit type, meter or health')
    return consumed


def original_single_target(machine, target_position, facing=(0,0,1)):
    """Normal target selector with one eligible other actor and no carried item."""
    cpu=machine.cpu
    cpu.mem_write(OWNER+0xb392,bytes((1,)))
    cpu.mem_write(OWNER+0xb394,struct.pack('>I',TARGET))
    cpu.mem_write(OWNER+0x87ac,bytes((99,0,99)))
    cpu.mem_write(OWNER+0xb2e8,struct.pack('>3f',*facing))
    cpu.mem_write(TARGET+0xb380,bytes((1,)))
    cpu.mem_write(OWNER+0xb300,struct.pack('>3f',0,7.2,0))
    cpu.mem_write(TARGET+0xb300,struct.pack('>3f',*target_position))
    machine.call('target',OWNER)
    return struct.unpack('>I',cpu.mem_read(OWNER+0xb3a0,4))[0]


def recover():
    dol=Dol(ROOT/'baserom.dol')
    machine=PowerPCMachine(dol, {'collision_init':(0x8003c3e0,None)})
    cpu=machine.cpu
    cpu.mem_write(0x801a5b44, struct.pack('>I', OWNER-0x520))
    characters={}
    for character in (0,1):
        cpu.mem_write(INFO, bytes((0,0,0,character)))
        machine.call('collision_init', OWNER+0xafb8, INFO)
        radius=struct.unpack('>f', cpu.mem_read(OWNER+0xafd0,4))[0]
        record=dol.read(0x8017d468+character*0xd8,0xd8)
        mapping=list(dol.read(0x8017d530+character*0xd8,10))
        windows={}
        for state in STATES:
            entry=dol.read(0x8017d03c+state*14,14)
            windows[str(state)]={'side':entry[10],'joint':mapping[entry[10]],'type':state if state<=2 else 3,
                'first':dol.read(0x8017cdc8+character*19+entry[11],1)[0],
                'last':dol.read(0x8017ce99+character*19+entry[11],1)[0]}
        snapshot,path=load_character(character)
        pointer=struct.unpack_from('>I',snapshot['object'],52)[0]
        binds={str(joint):list(struct.unpack('>3f',snapshot['cpu'].mem_read(pointer+joint*56+4,12)))
               for joint in sorted(set([16,25,mapping[7],mapping[8]]))}
        characters['Jerry' if character else 'Tom']={'body_radius':radius,'base_stats':list(record[:7]),
            'windows':windows,'socket_joints':mapping,'bind_points':binds,
            'gcd_sha256':hashlib.sha256(path.read_bytes()).hexdigest()}
    return {'status':'recovered','dol_sha1':dol.sha1,'characters':characters,
            'punch_radius':struct.unpack('>f',dol.read(0x800f3ee0,4))[0],
            'belly_extra_radius':struct.unpack('>f',dol.read(0x800f3ed8,4))[0],
            'invulnerable_states':[s for s in range(76) if int.from_bytes(dol.read(0x8017d03c+s*14,2),'big')&0x400],
            'scope':'Original unarmed states0,1,2,28,29 contact gates, hand sockets and runtime body radii. Target selection is separate; native currently chooses the sole other actor. No weapon, projectile, four-player selection, effects or landscape collision is established by this report.'}


def main():
    output=ROOT/'build/research/player-combat-original.json'
    output.parent.mkdir(parents=True,exist_ok=True)
    output.write_text(json.dumps(recover(),indent=2)+'\n',encoding='utf-8')
    print(output)


if __name__=='__main__':main()
