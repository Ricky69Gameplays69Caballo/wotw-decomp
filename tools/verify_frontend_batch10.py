"""Costume mapping and cheat-entry input comparisons (batch ten in progress)."""
from verify_frontend_batch04 import fixture,GAME,FRONTEND
from verify_frontend_batch09 import save_fixture
from verify_frontend_decomp import SELF,ALT

def code_fixture(h,**env):
    fixture(h,**env);h.write(SELF+0x1c,'I',ALT)
    h.write(ALT+0x40,'h',-12);h.write(ALT+0x44,'I',0x81080310)
    h.write(ALT+0x48,'h',20);h.write(ALT+0x4c,'I',0x81080320)
    h.write(SELF,'I',SELF+0x20);h.write(SELF+0x2f0,'2B',0,0)
    for i in range(8):h.write(SELF+0x2cc+i*4,'4s',b'x\0\0\0')
    h.write(0x800fc960,'I',60)

def tests(h):
    for player in range(4):
        for navigation in (5,6):
            for selected in (0x20,0xb0,0x140,0x1d0,0x260,0x2f0,0x380,0x410):
                code_fixture(h,controllers_present=3,controller_pressed={(navigation,player),(1,player)},return_value=100,code_callback_selection=selected)
                h.write(GAME+0x51c,'I',SELF+0x80000);h.write(SELF+0x800a4,'I',1)
                h.compare('func_80016FFC',SELF)
    for present in range(4):
        for network in (0,1):
            for blocked in (0,1):
                for selected in (0x20,0xb0,0x140,0x1d0,0x260,0x2f0,0x380,0x410):
                    for player in range(4):
                        code_fixture(h,controllers_present=present,input_blocked=blocked,controller_pressed={(1,player)},return_value=100)
                        h.write(GAME+0x51c,'I',SELF+0x80000);h.write(SELF+0x800a4,'I',network)
                        h.write(SELF,'2I',SELF+selected,SELF+selected);h.write(FRONTEND+0x560,'48I',*([0xa5a5a5a5]*48))
                        h.compare('func_80016FFC',SELF)
    for player in range(4):
        for key in (0,5,6):
            for clock in (100,1800,0xffffffff):
                code_fixture(h,controller_activity=1<<player,controller_pressed={(key,player)},return_value=clock,code_callback_selection=0xb0)
                h.write(GAME+0x51c,'I',SELF+0x80000);h.write(SELF+0x800a4,'I',0)
                h.compare('func_80016FFC',SELF)
    for adjustment in (-20,0,16):
        for rebind in (False,True):
            code_fixture(h,widget_rebind=rebind);h.write(GAME+0x514,'I',SELF+0x70000)
            for table in (ALT,ALT+0x100):
                h.write(table+0x38,'h',adjustment);h.write(table+0x3c,'I',0x81080200)
                h.write(table+0x30,'h',adjustment);h.write(table+0x34,'I',0x81080240)
            h.compare('func_80017674',SELF)
    for fill in (0,0xa5a5a5a5,0xffffffff):
        fixture(h);h.write(SELF,'512I',*([fill]*512));h.compare('func_80016BA8',SELF)
    for present in range(4):
        for network in (0,1,0xffffffff):
            for language in (0,3,4):
                for selected in (0,1,2,3):
                    code_fixture(h,controllers_present=present,language=language)
                    h.write(GAME+0x51c,'I',SELF+0x80000);h.write(SELF+0x800a4,'I',network)
                    h.write(SELF,'2I',SELF+0x2f0 if selected&1 else 0,SELF+0x2f0 if selected&2 else 0)
                    h.compare('func_80016C48',SELF)
    for adjustment in (-20,0,16):
        for rebind in (False,True):
            code_fixture(h,widget_rebind=rebind)
            for table in (ALT,ALT+0x100):
                h.write(table+0x38,'h',adjustment);h.write(table+0x3c,'I',0x81080200)
            h.compare('func_80016DE8',SELF)
    for age in (-10.,-1.,-.5,0.,.125,.5,.875,1.,2.,3.,10.,100.,281.,282.,283.,284.,1000.):
        for spacing in (0,1,2):
            fixture(h);h.write(SELF+0x1ac,'f',age);h.write(SELF+0x1b0,'3I',SELF+0x70000,0,0)
            for i in range(284):
                pointer=SELF+0x2000+i*16;h.write(0x801738d0+i*4,'I',pointer)
                content=b'' if spacing==0 or (spacing==1 and i%5!=0) else b'CREDITS'
                h.write(pointer,'8s',content+b'\0')
            h.compare('func_80016968',SELF)
    for state in (0,1,2,3,255):
        fixture(h);font=SELF+0x70000;h.write(GAME+0x514,'I',font)
        h.write(font+0x91c,'4I',0x1234,0,0,0);h.write(SELF+0x2f1,'B',state)
        for i in range(8):h.write(SELF+0x2cc+i*4,'4s',bytes([65+i,0,0,0]))
        h.compare('func_80016454',SELF)
    for fill in (0,0xa5a5a5a5,0xffffffff):
        fixture(h);h.write(SELF,'80I',*([fill]*80));h.compare('func_800165D8',SELF)
    for selected in range(256):
        fixture(h);h.write(SELF+0x20,'B',selected);h.compare('func_800166B4',SELF)
    for value in (0,1,8,120,127,128,129,0xffffffff):
        for step in (0,8,0xfffffff8,0xffffffff):
            for selected in (0,1,2,3,255):
                for clocks in ((100,100),(100,101),(130,130)):
                    fixture(h,clock_returns=clocks);h.write(SELF+0x20,'B',selected)
                    h.write(SELF+0xe0,'2I',value,step);h.write(0x801a5b28,'I',100)
                    h.write(0x800fc960,'I',0 if value%2 else 60)
                    h.compare('func_800166F0',SELF)
    for adjustment in (-24,0,12):
        fixture(h);h.write(SELF+0x1c,'I',ALT)
        h.write(ALT+0x38,'h',adjustment);h.write(ALT+0x3c,'I',0x81080200)
        h.write(ALT+0x30,'h',adjustment);h.write(ALT+0x34,'I',0x81080240)
        h.compare('func_80016804',SELF)
    fixture(h);h.write(GAME+0x514,'I',SELF+0x70000);h.compare('func_80016888',SELF)
    for age in (-10.,0.,1.,100.,1000.):
        for count in (-1,0,1,4):
            for pressed in (set(),{(2,0)},{(2,3)}):
                fixture(h,controller_pressed=pressed);h.write(SELF+0x1ac,'f',age)
                h.write(SELF+0xa0008,'i',count);h.compare('func_800168AC',SELF)
    for character in range(11):
        for costume in range(14):
            for allowed in (0,1,0xffffffff):
                for owned in ((),(0,),(2,1),(4,3,2,1,0)):
                    save_fixture(h);h.write(0x801a5b4d+character*6,'B',len(owned))
                    for i,value in enumerate(owned):h.write(0x801a5b48+character*6+i,'B',value)
                    h.compare('func_800295DC',character,costume,allowed)
    for unlock in (0,1,2,0xffffffff):
        save_fixture(h);h.write(0x801a5b48,'52I',*([0xa5a5a5a5]*52));h.compare('func_80029B8C',unlock)
    for blocked in (0,1,0xffffffff):
        for selected in (0x20,0xb0,0x100):
            for state in (0,1,2,3,255):
                for timer in (0,1,3,4,5,0xffffffff):
                    code_fixture(h,input_blocked=blocked);h.write(SELF,'I',SELF+selected)
                    h.write(SELF+0x2f1,'B',state);h.write(SELF+0x2ec,'I',timer)
                    h.compare('func_8001609C',SELF)
    for player in range(4):
        for mask in range(16):
            for index in (0,6,7,255):
                for valid in (0,1):
                    keys={(11+i,player) for i in range(4) if mask>>i&1}
                    code_fixture(h,controller_pressed=keys,code_valid=valid)
                    h.write(SELF+0x2f0,'B',index);h.compare('func_8001609C',SELF)
    for player in range(4):
        for selected in (0x20,0xb0,0x100):
            for key in (1,3,5,6):
                for callback in (None,0x20,0xb0):
                    code_fixture(h,controller_pressed={(key,player)},code_callback_selection=callback)
                    h.write(SELF,'I',SELF+selected);h.compare('func_8001609C',SELF)
