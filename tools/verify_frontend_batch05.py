"""Original-code comparisons for the fifth frontend/audio/OSD recovery batch."""
from verify_frontend_batch04 import fixture,BASE,SELF,ALT,GAME,FRONTEND,PLAYER

def tests(h):
    nodes=[BASE+0x1800+i*0x100 for i in range(4)]
    for present in (False,True):
        fixture(h);h.write(SELF+0x10,'2I',nodes[0] if present else 0,nodes[0] if present else 0)
        h.compare('func_80014024',SELF,nodes[1])
    for name in ('func_80014064','func_800141C8'):
        for multiple in (0,1):
            for slot in (0,1,3):
                for current in range(4):
                    for enabled,locked in ((15,0),(5,0),(8,0),(15,7),(0,0)):
                        fixture(h);h.write(SELF+0x10,'2I',nodes[0],nodes[-1]);h.write(SELF+0x18,'I',multiple)
                        h.write(SELF+(slot if multiple else 0)*4,'I',nodes[current])
                        for i,p in enumerate(nodes):
                            h.write(p+0x48,'3I',(enabled>>i)&1,1 if i==current else 0,(locked>>i)&1)
                            h.write(p+0x68,'2I',nodes[i+1] if i+1<4 else 0,nodes[i-1] if i else 0)
                        h.compare(name,SELF,slot)
    for fill in (0,0xa5,255):
        fixture(h);h.write(SELF,'1024B',*([fill]*1024));h.compare('func_80015D80',SELF)
    for adjust in (-12,0,16):
        for rebind in (False,True):
            fixture(h,widget_rebind=rebind);h.write(SELF+0x1c,'I',ALT)
            for table in (ALT,ALT+0x100):
                h.write(table+0x38,'h',adjust);h.write(table+0x3c,'I',0x81080200)
                h.write(table+0x50,'h',adjust);h.write(table+0x54,'I',0x81080220)
                h.write(table+0x30,'h',adjust);h.write(table+0x34,'I',0x81080240)
            h.compare('func_80015DC0',SELF)
    for layout in (0,1):
        for player in (0,1,2,3):
            for age in (0,1,20,21,22,29,30,44,255):
                for expanded in (0,1):
                    fixture(h);h.write(FRONTEND+0x5cc,'I',1);h.write(0x801a5c9c,'B',layout)
                    h.write(0x80182fc0+layout*0xd8,'6f',.1,.4,.2,.5,.01,.02)
                    h.write(0x80182fd8+layout*0xd8,'6f',.15,.2,.75,.8,.03,.04)
                    h.write(SELF+0x9fc+player*4,'I',PLAYER);h.write(PLAYER+0xb382,'B',player)
                    h.write(SELF+0x9d8+player*4,'I',expanded);h.write(SELF+0x9e8+player,'B',age)
                    h.write(SELF+0x750+player*8,'2f',.0125,-.025);h.write(SELF+0x98c+player*4,'I',127-player*20)
                    h.write(SELF+0x720+player*12,'I',0x17+player);h.compare('RenderHead2__4COSDUc',SELF,player)
    fixture(h);h.write(FRONTEND+0x5cc,'I',0);h.compare('RenderHead2__4COSDUc',SELF,0)
    for layout in (0,1):
        for player in (0,1,2,3):
            for age in (0,1,20,21,22,29,30,44,255):
                for expression in range(3):
                    fixture(h);h.write(0x801a5c9c,'B',layout)
                    h.write(0x80182fc0+layout*0xd8,'6f',.1,.4,.2,.5,.01,.02)
                    h.write(0x80182fd8+layout*0xd8,'6f',.15,.2,.75,.8,.03,.04)
                    h.write(0x80182ff0+layout*0xd8,'6f',.25,.5,.15,.45,.05,.06)
                    h.write(SELF+0x9ec+player*4,'I',PLAYER);h.write(PLAYER+0xb382,'B',player)
                    h.write(SELF+0x9d8+player*4,'I',1 if age else 0);h.write(SELF+0x9e8+player,'B',age)
                    h.write(SELF+0x750+player*8,'2f',.0125,-.025);h.write(SELF+0x98c+player*4,'I',127-player*20)
                    h.write(SELF+0x720+player*12,'3I',0x17,0x28,0x39)
                    h.write(PLAYER+0x87d8,'I',1 if expression==1 else 0)
                    h.write(PLAYER+0x87e0,'f',1. if expression==2 else 100.);h.write(PLAYER+0x87e8,'f',50.)
                    h.compare('RenderHead1__4COSDUc',SELF,player)
    for player in range(4):
        for active in (0,1):
            for initialized in (0,1):
                for value in (0.,1.,5.,10.,30.,59.,60.,100.):
                    fixture(h);h.write(GAME+0x2d534+player*0x38,'I',PLAYER)
                    h.write(PLAYER+0x87c8,'f',value);h.write(PLAYER+0x87d0,'B',active)
                    bar=SELF+player*0x14;h.write(bar+0x60c,'I',initialized);h.write(bar+0x610,'B',19)
                    h.write(bar+0x614,'3f',1.,2.,3.);h.write(PLAYER+0xb2f4,'3f',4.,5.,6.)
                    h.write(PLAYER+0x869c,'3f',7.,8.,9.);h.write(SELF+0x6b8,'3I',0x11,0x22,0x33)
                    h.compare('RenderWeaponPowerUp__4COSDUc',SELF,player)
    for player in range(4):
        for value in (0.,1.,5.,10.,30.,59.,60.,100.):
            for active in (0,1):
                fixture(h);actor=GAME+0x520+player*0xb400
                h.write(actor+0x87c8,'f',value);h.write(actor+0x87d0,'B',active)
                bar=SELF+player*0x14;h.write(bar+0x60c,'I',0);h.write(bar+0x610,'B',39)
                h.write(actor+0xb2f4,'3f',4.,5.,6.);h.write(actor+0x869c,'3f',7.,8.,9.)
                h.write(SELF+0x6b8,'3I',0x11,0x22,0x33);h.compare('func_80061DA4',SELF,player)
    for layout in (0,1):
        for player in range(4):
            for expression in range(3):
                fixture(h);actor=GAME+0x520+player*0xb400;h.write(0x801a5c98,'B',layout)
                for offset in (0,0x30,0x90):h.write(0x80182e08+layout*0xa8+offset,'6f',.1,.2,.3,.4,.05,.06)
                h.write(actor+0xb382,'5B',player,player,0,player,player%2)
                h.write(SELF+0x98c,'7I',127,120,100,90,80,70,60)
                h.write(actor+0x87d8,'I',1 if expression==1 else 0)
                h.write(actor+0x87e0,'f',1. if expression==2 else 100.);h.write(actor+0x87e8,'f',50.)
                h.write(0x80182dc8+(player%2)*16,'4I',20,40,60,80);h.compare('func_8006160C',SELF,player)
    for name in ('RenderHealthBar1__4COSDUc','RenderHealthBar2__4COSDUc'):
        for layout in (0,1):
            for player in range(4):
                for age in (0,7,8,9,10,15,21,22,29,30,44,255):
                    for expanded in (0,1):
                        fixture(h);h.write(0x801a5c9c,'B',layout);h.write(FRONTEND+0x5cc,'I',1)
                        h.write(0x80182f78+layout*0xd8,'6f',.1,.4,.2,.5,.01,.2)
                        h.write(0x80182f90+layout*0xd8,'6f',.15,.35,.6,.8,.02,.3)
                        h.write(SELF+0x9ec+player*4,'I',PLAYER);h.write(SELF+0x9fc+player*4,'I',PLAYER)
                        h.write(SELF+0x9d8+player*4,'I',expanded);h.write(SELF+0x9e8+player,'B',age)
                        h.write(SELF+0x98c+player*4,'I',127-player*20)
                        h.write(PLAYER+0x87bc+0x2c,'f',97.5);h.write(PLAYER+0x87bc+0x24,'f',62.25)
                        h.compare(name,SELF,player)
    fixture(h);h.write(FRONTEND+0x5cc,'I',0);h.compare('RenderHealthBar2__4COSDUc',SELF,0)
    for mode in (0,1,2,3):
        for selected in (0,1,2):
            for keys in (set(),{15},{5},{6},{1},{4},{3},{2},{1,2},{5,1},{6,1},{1,4,3}):
                fixture(h,keys=keys);h.write(SELF+0x77c,'4B',mode,3,selected,0)
                h.write(SELF+0xa18,'2B',2,1);h.write(SELF+0x28,'I',1)
                audio=BASE+0xd0000;h.write(GAME+0x2d894,'I',audio);h.write(audio,'2f',.75,.25)
                h.write(SELF+0x9b0,'2f',75.,25.);h.write(0x801a5c08,'2f',.75,.25)
                h.write(GAME+0x2d884,'I',BASE+0xe0000);h.compare('func_80062A44',SELF)
    for layout in (0,1):
        for player in (0,1,2):
            for active in (0,1):
                for charge in (0.,50.,100.):
                    for frame in (0,17,18,35):
                        fixture(h);h.write(0x801a5c9c,'B',layout)
                        h.write(0x80182fa8+layout*0xd8,'6f',.1,.4,.2,.5,.01,.2)
                        h.write(0x80183008+layout*0xd8,'6f',.15,.2,.8,.85,.03,.04)
                        h.write(SELF+0x9ec+player*4,'I',PLAYER);h.write(PLAYER+0x87d8,'I',active)
                        h.write(PLAYER+0x87d4,'f',charge);h.write(PLAYER+0x87dc,'h',150)
                        h.write(SELF+0x2c,'B',frame);h.write(SELF+0x664+player*0x14,'f',.25)
                        h.write(SELF+0x98c+player*4,'I',127);h.write(SELF+0x6d0,'4I',10,20,30,40)
                        h.write(GAME+0x2c4+player,'B',3);h.compare('RenderStaticOSDParts__4COSDUc',SELF,player)
    valid_entries=[(0,0,0),(0,1,0),(0,2,0),(4,0,0),(4,1,1),(5,0,0),(5,1,0),(6,1,0),(1,0,0),(0,255,0)]
    for mode,entry,special in valid_entries:
        for flags in (0,1):
            fixture(h,allocation_pool=True);h.write(FRONTEND+0x5d0,'I',special)
            h.write(SELF+0x5be,'B',mode);h.write(0x801a5bfc,'I',flags)
            h.write(GAME+0x2d8b8,'I',flags);h.write(GAME+0x2d8e4,'I',flags)
            h.write(ALT+0x10,'h',-8);h.write(ALT+0x14,'I',0x81080100)
            h.write(ALT+0x18,'h',0);h.write(ALT+0x1c,'I',0x81080100)
            h.write(ALT+0x30,'h',8);h.write(ALT+0x34,'I',0x81080100)
            for machine in h.machines:machine.cpu.mem_write(0x81500000,b'\xa5'*0x160000)
            h.compare('Initialise__9CFrontEndUcUc',SELF,entry,0)
    for timed in (0,1):
        for special in (0,1):
            for wait in (0,1):
                for remaining in (0,1,30,60,120,180,360,660,700,720):
                    for sent in (0,1):
                        fixture(h);h.write(SELF+0x9c4,'I',1);h.write(SELF+0x9bc,'2I',timed,wait)
                        h.write(SELF+0x9b8,'I',remaining);h.write(SELF+0x9d0,'I',sent);h.write(SELF+0x9cc,'I',remaining)
                        h.write(FRONTEND+0x5d0,'I',special)
                        for i in range(4):
                            actor=GAME+0x520+i*0xb400;h.write(actor+0xb3ec,'B',i%2);h.write(actor+0xb384,'B',i)
                        h.write(GAME+0x2d884,'I',BASE+0xe0000);h.compare('func_8005E70C',SELF)
    for timed,special,wait,key in ((1,0,0,0x12),(1,0,0,0x11),(0,0,0,0x12),(0,0,0,0x11),(0,1,0,0x11),(0,0,1,0x13)):
        for released in (False,True):
            env={'controller_released' if released else 'controller_pressed':{(key,0)}}
            fixture(h,**env);h.write(SELF+0x9c4,'I',1);h.write(SELF+0x9bc,'2I',timed,wait)
            h.write(SELF+0x9b8,'I',120);h.write(SELF+0x9cc,'I',100);h.write(SELF+0x9d0,'I',0)
            h.write(FRONTEND+0x5d0,'I',special);h.write(GAME+0x2d874,'B',1)
            h.write(GAME+0x520+0xb3ec,'B',0);h.write(GAME+0x520+0xb384,'B',0)
            h.write(GAME+0x2d884,'I',BASE+0xe0000);h.compare('func_8005E70C',SELF)
    fixture(h);h.write(SELF+0x9c4,'I',0);h.compare('func_8005E70C',SELF)
