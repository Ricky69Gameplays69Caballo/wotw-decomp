"""Language-selection frontend recovery comparisons (batch eleven)."""
from verify_frontend_batch10 import code_fixture
from verify_frontend_decomp import SELF,ALT,RECORD,OUT
from verify_frontend_batch04 import GAME,FRONTEND,BASE

def tests(h):
    for language in (0,1,5,6,255,256,0xffffffff):
        code_fixture(h);h.compare('func_80010040',language)
        code_fixture(h);h.compare('func_80010078')
    for language in range(256):
        for name in ('func_80010054','func_8001006C'):
            code_fixture(h);h.write(0x8010d138,'B',language);h.compare(name)
    for sound in (0,1,19,0xffffffff):
        for record in (0,RECORD):
            code_fixture(h,generated_record=record);h.write(RECORD+0x44,'I',2)
            h.compare('StartFeSound__6CAudioi',SELF,sound)
            for name in ('StartGenericSound__6CAudioi','StartCommentarySound__6CAudioi'):
                for bank in (0,1,255):
                    code_fixture(h,generated_record=record);h.write(RECORD+0x44,'I',2)
                    h.write(SELF+0x1d,'2B',bank,bank^0x80);h.compare(name,OUT,SELF,sound)
    for tick in (0,1,298,299,300,0xffffffff):
        for fps in (0,1,60,0x80000000):
            for blocked in (0,1):
                code_fixture(h,input_blocked=blocked);h.write(SELF+0x20,'I',tick);h.write(0x800fc960,'I',fps)
                h.compare('func_80017C70',SELF)
    for mode in (0,1,4):
        for winner in (0,1,3,4,66):
            for teams in (0,1):
                for replay in (0,1,2):
                    code_fixture(h);h.write(FRONTEND+0x5be,'B',mode);h.write(FRONTEND+0x5bd,'B',10)
                    h.write(FRONTEND+0x560,'B',1);h.write(FRONTEND+0x577,'B',0)
                    h.write(FRONTEND+0x5d0,'I',replay);h.write(GAME+0x2d8a0,'I',1 if replay==2 else 0)
                    h.write(GAME+0x2cb,'B',0);h.write(GAME+0x2d874,'2B',2,2 if teams else 1)
                    group=GAME+0x2d520;h.write(group+1,'B',2)
                    for i in range(2):
                        player=BASE+0x10000+i*0x10000;h.write(group+8+i*4,'I',player)
                        h.write(player+0xb3ec,'B',i);h.write(player+0xb385,'2B',winner,winner)
                    h.write(FRONTEND+0x5bc,'B',2)
                    for row in range(2):
                        slot=FRONTEND+0x560+row*23;h.write(slot+3,'B',2);h.write(slot+14,'2B',row,row+1)
                    h.compare('func_80017CF4',SELF)
    for adjustment in (-20,0,16):
        for rebind in (False,True):
            code_fixture(h,widget_rebind=rebind)
            for table in (ALT,ALT+0x100):
                h.write(table+0x38,'h',adjustment);h.write(table+0x3c,'I',0x81080200)
            h.compare('func_80018038',SELF)
    for mode in (0,1,4,255):
        for character in range(11):
            code_fixture(h,costume_index=character);h.write(FRONTEND+0x5be,'B',mode);h.write(FRONTEND+0x5bd,'B',12)
            for row in range(2):
                h.write(FRONTEND+0x56b+row*23,'B',character);h.write(0x801a5b48+character*6,'B',character+1)
            h.compare('func_8001814C',SELF)
    code_fixture(h);h.compare('func_8001812C',SELF)
    for adjustment in (-20,0,16):
        for rebind in (False,True):
            code_fixture(h,widget_rebind=rebind)
            for table in (ALT,ALT+0x100):
                h.write(table+0x38,'h',adjustment);h.write(table+0x3c,'I',0x81080200)
            h.compare('func_80017B38',SELF)
    for language in (0,1,2,3,4,5,6,255,0xffffffff):
        for selection in (0x30,0x170,0xd0,0x210,0x2b0,0x350,0x500):
            for blocked in (0,1):
                code_fixture(h,language=language,input_blocked=blocked)
                h.write(SELF,'I',SELF+selection)
                for i,offset in enumerate((0x30,0x170,0xd0,0x210,0x2b0,0x350)):
                    h.write(SELF+offset+0x3c,'2f',i*.1,i*.2)
                h.compare('func_8001780C',SELF)
    for player in range(4):
        for keys in ({1},{3},{4},{3,4},{1,3,4}):
            code_fixture(h,controller_pressed={(key,player) for key in keys},code_callback_selection=0x210)
            h.compare('func_8001780C',SELF)
    for language in (0,1,2,3,4,5,6,0xffffffff):
        for adjustment in (-20,0,24):
            code_fixture(h,language=language);h.write(ALT+0x50,'h',adjustment);h.write(ALT+0x54,'I',0x81080220)
            h.write(SELF+0x5b8,'2I',0x12345678,0x87654321)
            for i,offset in enumerate((0x30,0x170,0xd0,0x210,0x2b0,0x350)):
                h.write(SELF+offset+0x3c,'2f',i*.125,i*.25)
            h.compare('func_80017A48',SELF)
    code_fixture(h);h.compare('func_80017A28',SELF)
