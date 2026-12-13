"""Execute the original skin kernel; emulate only its scalar quantized memory ops."""
import struct
from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import UC_PPC_REG_0,UC_PPC_REG_FPR0,UC_PPC_REG_PC

def original_skin(snapshot,array,attribute_count,entries,scale):
    cpu=snapshot["cpu"];machine=snapshot["machine"]
    def word(p):return struct.unpack(">I",cpu.mem_read(p,4))[0]
    extra=array+attribute_count*8
    joints,weights,positions=(word(extra+n) for n in (4,12,20))
    normals=word(array+12);output=0x81300000;normal_output=0x81320000
    machine.functions["skin"]=(0x800b1568,None);machine.symbols["skin"]=0x800b1568
    # qr5=S16 position, qr2=U8 weight, qr4=S8 normal. This kernel
    # uses W=1 only, so each operation touches a single scalar FPR lane.
    def hook(uc,address,size,user):
        instruction=word(address);opcode=instruction>>26
        if opcode not in (56,60):return
        if not (instruction&0x8000):raise ValueError("Unexpected paired-lane skin instruction")
        fr=(instruction>>21)&31;ra=(instruction>>16)&31;qr=(instruction>>12)&7;disp=instruction&4095
        if disp&2048:disp-=4096
        pointer=(cpu.reg_read(UC_PPC_REG_0+ra) if ra else 0)+disp
        if qr not in (2,4,5):raise ValueError("Unexpected skin quantization register")
        if opcode==56:
            fmt={2:">B",4:">b",5:">h"}[qr];n=2 if qr==5 else 1
            value=struct.unpack(fmt,cpu.mem_read(pointer,n))[0]
            cpu.reg_write(UC_PPC_REG_FPR0+fr,struct.unpack(">Q",struct.pack(">d",float(value)))[0])
        else:
            if qr!=4:raise ValueError("Unexpected skin quantized store")
            value=struct.unpack(">d",struct.pack(">Q",cpu.reg_read(UC_PPC_REG_FPR0+fr)))[0]
            cpu.mem_write(pointer,struct.pack(">b",max(-128,min(127,int(value)))))
        cpu.reg_write(UC_PPC_REG_PC,address+4)
    handle=cpu.hook_add(UC_HOOK_CODE,hook,begin=0x800b1568,end=0x800b194c)
    try:
        cpu.reg_write(UC_PPC_REG_FPR0+1,struct.unpack(">Q",struct.pack(">d",1/scale))[0])
        machine.call("skin",output,normal_output,positions,normals,joints,weights,entries,0x81208000,instruction_budget=2000000)
        raw=bytes(cpu.mem_read(output,entries*12))
        return [tuple(f*scale for f in struct.unpack_from(">3f",raw,i*12)) for i in range(entries)]
    finally:cpu.hook_del(handle)
