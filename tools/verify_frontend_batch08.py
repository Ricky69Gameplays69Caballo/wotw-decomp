"""Option, character-choice and composite frontend control comparisons."""
import random
from verify_frontend_batch04 import fixture,GAME,FRONTEND
from verify_frontend_decomp import SELF,BASE

def tests(h):
    rng=random.Random(0x12240)
    for name in ('func_80011644','func_8001170C','func_80011D70','func_800123B4','func_80012B58'):
        for pattern in (0,0xa5a5a5a5,0xffffffff):
            fixture(h);h.write(SELF,'640I',*([pattern]*640));h.compare(name,SELF)
    for kind in range(256):
        for choice in (0,1,2,3,4,5,0xffffffff):
            fixture(h);h.write(SELF+0x739,'B',kind);h.compare('func_8001210C',SELF,choice)
    for name in ('func_80011DD4','func_80012240','func_800122CC','func_80012358'):
        for row in (0,1,3):
            for kind in range(6):
                for index in (0,1,4,5,254,255):
                    fixture(h);h.write(SELF+0x738,'3B',row,255,index)
                    h.write(FRONTEND+0x56b+row*23,'B',kind)
                    h.write(0x801a5b48+kind*6,'6B',11,22,33,44,55,(kind*51)%256)
                    h.compare(name,SELF)
    for enabled in (0,1,0xffffffff):
        fixture(h);h.write(SELF+0x44,'I',enabled);h.compare('func_80012210',SELF)
    for x,y in ((0.,0.),(1.,1.),(-1.,-1.),(.33333334,1.75),(100.,-50.)):
        fixture(h);h.compare('func_800127E8',SELF,fargs=(x,y))
        for state in (0,1,2,0xffffffff):
            fixture(h);h.write(SELF+0x8d0,'2f',x,y);h.compare('func_80012AD0',SELF,state)
    colors=[BASE+0x1800+i*16 for i in range(11)]
    for selected in range(11):
        for alias in (False,True):
            fixture(h)
            for i,color in enumerate(colors):
                h.write(SELF+0x9c+i*0x2c,'I',colors[0] if alias else color)
                h.write(color,'4I',1,2,3,4)
            h.compare('func_80012A88',SELF,selected)
    for name in ('func_8001288C','func_80012988'):
        for row,column in ((0,0),(1,0),(2,1),(3,3)):
            for initial in range(11):
                for locked in (0,1):
                    fixture(h);h.write(FRONTEND+0x5be,'B',locked)
                    h.write(FRONTEND+0x56b,'B',2)
                    h.write(FRONTEND+0x56b+row*23+column,'B',initial)
                    h.write(0x801a5b8c,'11I',*(1 if i in (0,2,5,8,9,10) else 0 for i in range(11)))
                    h.compare(name,SELF,row,column)
