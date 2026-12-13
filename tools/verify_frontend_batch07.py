"""Original bitmap, label, sparkle and paired-label behavior comparisons."""
import random
from verify_frontend_batch04 import fixture,GAME,FRONTEND
from verify_frontend_decomp import SELF,OUT,BASE

def tests(h):
    rng=random.Random(0x10700)
    for name in ('__9FE_CLabel','func_80010E88','func_80010F4C','func_800112E4','func_8001150C','func_800113EC'):
        for seed in (0,1,17,255):
            for language in (0,1):
                fixture(h,random_seed=seed);h.write(SELF,'384I',*(rng.getrandbits(32) for _ in range(384)))
                h.write(GAME+0x514,'I',BASE+0x70000);h.write(0x801a5bfc,'I',language)
                h.compare(name,SELF)
    for flags in (0,1,2,3,0xffffffff):
        fixture(h);h.compare('func_8001080C',SELF,flags)
    for word in (0,1,0xffff,0x80000000,0xffffffff):
        fixture(h);h.compare('func_80011420',SELF,word,word^0x80)
        fixture(h);h.write(OUT,'8s',b'kitchen\0');h.compare('func_80010700',SELF,FRONTEND,OUT)
    for enabled in (0,1,0xffffffff):
        for language in (0,1):
            for case in range(8):
                for name in ('func_80010740','func_80011094','func_80011464','func_800114A8','func_80010EDC'):
                    fixture(h);h.write(SELF,'384I',*(rng.getrandbits(32) for _ in range(384)))
                    h.write(GAME+0x514,'I',BASE+0x70000);h.write(0x801a5bfc,'I',language)
                    h.write(SELF+0x44,'I',enabled);h.write(SELF+0x3c,'2f',case*.25,-case*.125)
                    h.write(SELF+0x94,'2f',.5,.75)
                    h.write(SELF+0x74,'20I',*((case*40+i*7)%360 for i in range(20)))
                    h.compare(name,SELF)
    for scale in (-10.,-.25,0.,.25,1.,100.):
        fixture(h);h.compare('func_80011284',SELF,fargs=(scale,scale*.5))
    for language in (0,1):
        for alpha in (0,1,2,126,127,128,0xffffffff,0x80000000):
            for step in (0,1,2,0xffffffff,0xfffffffe,0x80000000):
                fixture(h);h.write(0x801a5bfc,'I',language)
                for i in range(20):
                    h.write(SELF+0x490+i*16,'I',alpha);h.write(SELF+0xc4+i*4,'I',step)
                h.compare('func_80011194',SELF)
