"""Sprite and control comparisons completing frontend batch six."""
import random
from verify_frontend_decomp import SELF,OUT,BASE

def tests(h):
    rng=random.Random(0x8001009c)
    for case in range(40):
        for name in ('func_8001009C','func_80010418','__11FE_CControl','__10FE_CBitmap'):
            h.reset();h.write(SELF,'64I',*(rng.getrandbits(32) for _ in range(64)))
            h.compare(name,SELF)
    for name in ('func_80010620','func_800106D0'):
        for flag in (0,1,2,3,0x80000000,0xffffffff):
            h.reset();h.compare(name,SELF,flag)
    for name in ('setCurrentShader__9C2DSpritePc','func_8001034C'):
        for scale in (-2.,0.,.5,1.,100.):
            h.reset();h.write(SELF,'2I',0x4433,0x7788);h.write(OUT,'8s',b'kitchen\0')
            if name.startswith('setCurrent'):h.compare(name,SELF,OUT)
            else:h.compare(name,SELF,fargs=(scale,scale*.5))
    for width,total in ((0,640),(1,1),(320,640),(65535,65536),(0x80000000,0xffffffff),(0xffffffff,7)):
        for scale in (-3.,0.,.33333334,1.,10.):
            for name in ('func_800101D0','func_80010254'):
                h.reset(sprite_width=width,sprite_total_width=total,sprite_height=total,sprite_total_height=width or 1)
                h.write(SELF,'2I',0x11,0x22);h.write(SELF+0x18,'2f',scale,scale*.25)
                h.compare(name,SELF,fargs=(scale,))
    for case in range(80):
        h.reset();h.write(SELF,'2I',0x1122,0x3344)
        h.write(SELF+8,'8f',*(rng.uniform(-100.,100.) for _ in range(8)))
        h.write(SELF+0x28,'I',OUT);h.write(OUT,'4I',1,2,3,4)
        h.compare('func_80010108',SELF)
    sources=[BASE+0x400+i*0x40 for i in range(4)]
    for case in range(80):
        for name in ('func_800103D4','func_8001044C'):
            h.reset()
            h.write(SELF,'32I',*(rng.getrandbits(32) for _ in range(32)))
            for source in sources:h.write(source,'2I',rng.getrandbits(32),rng.getrandbits(32))
            a=SELF+0x10 if case%3==0 else sources[0]
            b=SELF+0x2c if case%5==0 else sources[1]
            if name=='func_800103D4':h.compare(name,SELF,a,b)
            else:h.compare(name,SELF,a,b,sources[2],sources[3],fargs=(case*.25,))
    for active in (0,1):
        for duration in (-1.,0.,.25,1.,10.,100.):
            for age in (-2.,0.,.25,1.,99.,100.):
                h.reset();h.write(SELF,'8f',*(rng.uniform(-100.,100.) for _ in range(8)))
                h.write(SELF+0x20,'2f',duration,age);h.write(SELF+0x28,'I',active)
                h.compare('func_800104EC',SELF)
