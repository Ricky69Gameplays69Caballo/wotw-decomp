"""Original level preview and pause-highlight comparisons."""
from verify_frontend_batch04 import fixture,GAME,FRONTEND
from verify_frontend_decomp import SELF,BASE

def save_fixture(h,**env):
    fixture(h,**env)
    h.write(0x801a5b48,'52I',*([0]*52))
    for character in range(11):
        h.write(0x80174030+character*16,'16B',0,1,2,3,4,5,6,7,8,9,10,11,12,0,0,(character+1)%11)
        h.write(0x801a5b48+character*6,'6B',0,1,2,3,4,5)

def tests(h):
    for value in (0,1,0xffffffff,0x80000000):
        fixture(h);h.compare('func_8001598C',SELF,value)
        fixture(h);h.write(SELF+0x5c,'I',value);h.compare('func_80015994',SELF)
    for character in range(11):
        for progress in range(5):
            save_fixture(h);h.write(FRONTEND+0x5c0,'B',progress);h.compare('SAVE_GetNextLevelInProgression__FUc',character)
            for level in (0,3,6,9,12,255):
                save_fixture(h);h.write(FRONTEND+0x5c0,'B',progress)
                h.compare('SAVE_IsLevelAvailableInProgression__FUcUc',character,level)
        save_fixture(h);h.compare('SAVE_GetUnlockedCharacter__FUc',character)
        for level in (0,1,3,6,9,12,255):
            save_fixture(h);h.compare('SAVE_GetNextOpponentFromLevel__FUcUc',character,level)
        for count in (0,1,4,5):
            for value in (0,1,4,5,255,0xffffffff):
                save_fixture(h,costume_index=value);h.write(0x801a5b4d+character*6,'B',count)
                h.compare('SAVE_IsCostumeUnlocked__FUcUc',character,12)
        for present in (0,1,2):
            for count in (0,4,5):
                save_fixture(h,costume_present=present,costume_index=0x103);h.write(0x801a5b4d+character*6,'B',count)
                h.compare('SAVE_UnlockCostume__FUcUc',character,12)
    for character in range(11):
        for progress in (0,3,4,5,254,255):
            for mode in (0,1):
                for unlocked in (0,3,11):
                    save_fixture(h,costume_present=mode);h.write(FRONTEND+0x5be,'B',mode)
                    h.write(FRONTEND+0x5c0,'B',progress);h.write(FRONTEND+0x5d4,'I',progress%2)
                    h.write(0x801a5b8c,'11I',*(1 if i<unlocked else 0 for i in range(11)))
                    h.compare('SAVE_UpdateProgression__FUc',character)
    for name in ('func_80029AA0','func_80029B14'):
        for fill in (0,0x12345678,0xffffffff):
            save_fixture(h);h.write(0x801a5b48,'52I',*([fill]*52));h.compare(name)
    for selected in (-1,0,1,2,3):
        for duplicate in (False,True):
            fixture(h);h.write(GAME+0x2d8bc,'I',0xa5a5a5a5)
            for i in range(8):h.write(SELF+0x2cc+i*4,'4s',bytes([65+i,0,0,0]))
            for i in range(4):
                pointer=BASE+0x2000+i*32;h.write(0x801738c0+i*4,'I',pointer)
                code=b'ABCDEFGH' if i==selected or duplicate else b'XXXXXXXX'
                h.write(pointer,'9s',code+b'\0')
            h.compare('func_80015F54',SELF)
    for immediate in (0,1,2,0xffffffff):
        for old in range(11):
            for current in range(11):
                fixture(h);h.write(FRONTEND+0x5bd,'B',current);h.write(SELF+0x1b2,'B',old)
                h.write(0x80173790,'11B',*(i%4 for i in range(11)))
                h.write(0x8017379c,'4I',0,300,0xffffff00,600)
                h.compare('SetSky__9FE_CLevelb',SELF,immediate)
    for bias in (0,1,12,255):
        fixture(h,geometry_bias=bias);h.write(FRONTEND+0x440,'I',BASE+0x80000)
        h.compare('func_80012D44',SELF)
    vertices=BASE+0x90000
    for shift in (0,1,-1,2,-3,32767,-32768,0x7fffffff,-0x80000000):
        for groups in ((),((vertices,0),),((vertices,5),),((vertices,5),(vertices+40,3)),((vertices,5),(vertices,5))):
            for selected in (0,6,12):
                fixture(h,vertex_groups=groups);h.write(SELF+0x144,'I',BASE+0x80000)
                h.write(SELF+0x1a4,'i',shift);h.write(FRONTEND+0x5bd,'B',selected)
                h.write(SELF+0x110,'13I',*(BASE+0x80000+i*0x9c for i in range(13)))
                h.write(vertices,'32H',*(i*2000 for i in range(32)))
                h.compare('func_80012B9C',SELF)
    for state in (0,1,2,3,255):
        for tick in (0,1,4,5,14,15,25,26,254,255):
            for rising in (0,1,0xffffffff):
                for selected in (0,2):
                    fixture(h);h.write(SELF+0x20,'3B',state,tick,tick)
                    h.write(SELF+0x24,'I',rising);h.write(SELF+0x77e,'B',selected)
                    h.write(SELF+0x7e0,'3f',.15,-.25,1.25);h.compare('func_800627FC',SELF)
