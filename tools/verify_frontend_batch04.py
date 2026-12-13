"""Deterministic original-code comparisons for frontend/audio/OSD batch 04."""
import struct

BASE=0x81200000
SELF=BASE;RECORD=BASE+0x400;ALT=BASE+0x600;DESC=BASE+0x200
GAME=BASE+0x50000;PLAYER=BASE+0x10000;FRONTEND=BASE+0x40000;CAMERA=BASE+0x90000

def f32(v):return struct.unpack('>f',struct.pack('>f',v))[0]

def fixture(h,**env):
    h.reset(**env);h.write(0x801a5b44,'I',GAME);h.write(GAME+0x518,'I',FRONTEND)
    h.write(GAME+0x2d88c,'I',SELF);h.write(GAME+0x4fc,'I',BASE+0xa0000)
    h.write(GAME+0x2d8a8,'2I',0,0);h.write(GAME+0x2d894,'I',0x1147)
    h.write(GAME+0x2d878,'I',CAMERA);h.write(CAMERA+0x2ec,'6f',4.,5.,6.,1.,2.,3.)
    h.write(GAME+0x2b4,'I',0);h.write(GAME+0x2bc,'I',0);h.write(GAME+0x2c9,'B',0)
    h.write(GAME+0x2d874,'2B',4,4);h.write(0x800fc960,'I',60)
    h.write(FRONTEND+0x5bd,'2B',0,0);h.write(FRONTEND+0x5c8,'2I',0,0)

def tests(h):
    for level in (0,1,3):
        for characters in ([],[0],[0,0],[0,1,0,1],[0,1,2,3],[3,2,3,1]):
            fixture(h);h.write(DESC,str(len(characters)+1)+'B',*characters,0)
            h.compare('func_8007B0A4',SELF,level,len(characters),DESC)
    for mode in (0,1,3,6,7,8,11,12,255):
        for elapsed in (0,4,14,15,65535):
            for initialized in (0,1):
                fixture(h,music_active={SELF+0x68:0,SELF+0x70:1})
                h.write(SELF,'2f',.75,.5);h.write(SELF+0x22,'B',0);h.write(SELF+0x24,'H',elapsed)
                h.write(SELF+0x28,'I',initialized);h.write(SELF+0x68,'4I',0,0,0,0)
                h.write(FRONTEND+0x5bd,'B',mode);h.compare('func_8007B378',SELF)
    for counter in (1,4,255):
        fixture(h);h.write(SELF+0x22,'B',counter);h.compare('func_8007B378',SELF)
    for active in ({SELF+0x68:1,SELF+0x70:0},{SELF+0x68:1,SELF+0x70:1}):
        for mode in (0,7,11,12):
            fixture(h,music_active=active);h.write(SELF,'2f',.3,.6);h.write(SELF+0x22,'B',0)
            h.write(SELF+0x28,'I',1);h.write(SELF+0x68,'4I',0,0,0,0);h.write(FRONTEND+0x5bd,'B',mode)
            h.compare('func_8007B378',SELF)
    fixture(h);h.write(GAME+0x2d8ac,'I',1);h.write(SELF,'2f',.3,.6);h.write(SELF+0x22,'B',0);h.compare('func_8007B378',SELF)
    for slot in range(4):
        for request in (0,1):
            for initialized in (0,1):
                fixture(h);player=GAME+0x520+slot*0xb400;timer=SELF+slot*0x14
                h.write(SELF+0x92c+slot*4,'I',request);h.write(timer+0x93c,'I',initialized);h.write(timer+0x940,'B',37)
                h.write(timer+0x944,'3f',1.,2.,3.);h.write(player+0xb2f4,'3f',4.,5.,6.);h.write(player+0x869c,'3f',8.,9.,10.)
                h.compare('func_800621A4',SELF,slot)
    for mode in range(7):
        for visible in (0,1):
            for team in (0,1):
                for count in (0,1,4):
                    fixture(h);h.write(0x801a5bf4,'I',team);h.write(SELF+0xa18,'B',mode);h.write(SELF+0xa0c,'I',visible)
                    h.write(SELF+0x28,'I',team);h.write(SELF+0x2c,'B',35);h.write(SELF+0x9d8,'4I',1,1,0,1)
                    h.write(SELF+0x9e8,'4B',44,43,45,255);h.write(GAME+0x2d874,'2B',count,count)
                    h.write(FRONTEND+0x5be,'B',4 if team else 0);h.compare('Render__4COSD',SELF)
    fixture(h,render_mode=5);h.write(SELF+0xa18,'B',0);h.write(SELF+0xa0c,'I',1);h.compare('Render__4COSD',SELF)
    for layout in (0,1):
        for teams in (0,1):
            for split in (0,1):
                for enabled in ([],[0],[1,3],list(range(4))):
                    fixture(h);h.write(FRONTEND+0x5be,'B',4 if teams else 0);h.write(FRONTEND+0x5cc,'I',split)
                    for i in range(4):
                        player=GAME+0x520+i*0xb400;h.write(player+0xb388,'I',1 if i in enabled else 0)
                        h.write(player+0xb300,'3f',i+.25,-i-.5,10.)
                    h.compare('ComputeFadeLevels__4COSDUc',SELF,layout)
    for event in (0,0x103,0x105,0x107,0x403,0xffffffff):
        for osd_mode in (0,1,2,5):
            for flags in (0,1,2,3):
                fixture(h);h.write(SELF+0xa18,'B',osd_mode);h.write(GAME+0x2d8a8,'2I',flags&1,flags&2)
                h.write(GAME+0x2b4,'I',flags&1);h.write(GAME+0x2bc,'I',flags&2);h.write(GAME+0x2c9,'B',flags&1)
                h.write(FRONTEND+0x5c8,'I',flags&1)
                for i in range(4):
                    h.write(GAME+0x2d528+i*0x38,'3I',PLAYER,PLAYER+0x100,PLAYER+0x200)
                h.write(PLAYER+0xb388,'I',flags&1)
                h.compare('OSD_EventHandler__FUiUiUi',event,1,0x8b)
    fixture(h,redirect_osd=True);h.write(SELF+0xa18,'B',1);h.compare('OSD_EventHandler__FUiUiUi',0x107,0x11,0x22)
    for slot in range(4):
        for charge in (0.,94.,95.,97.,100.,110.,float('nan')):
            for active in (0,1):
                fixture(h);player=GAME+0x520+slot*0xb400;h.write(SELF+0x9ec+slot*4,'I',PLAYER)
                h.write(PLAYER+0xb3ec,'B',0);h.write(player+0x87d4,'f',charge);h.write(player+0x87d8,'I',active)
                bar=SELF+slot*0x14;h.write(bar+0x65c,'I',0);h.write(bar+0x660,'B',11)
                h.write(bar+0x664,'2f',.1,0.);h.write(bar+0x66c,'I',1);h.write(SELF+0x770,'2I',0,0)
                h.compare('func_8006093C',SELF,slot)
    for layout in (0,1):
        for team in (0,1,3):
            for health in ((100.,75.),(1.,0.),(-5.,150.),(97.125,62.75)):
                fixture(h);h.write(0x801a5c98,'B',layout);h.write(0x80182e08+layout*0xa8+0x18,'6f',.1,.2,.3,.4,.01,.15)
                h.write(SELF+0x98c,'7I',127,120,100,90,80,70,60);h.write(GAME+0x520+0xb385,'2B',team,1)
                h.write(GAME+0x520+0x87bc+0x2c,'f',health[0]);h.write(GAME+0x520+0x87bc+0x24,'f',health[1])
                h.compare('func_800612E4',SELF,0)
    for layout in (0,1):
        for slot in range(4):
            for timer in (0,1,90,180,181):
                fixture(h);h.write(0x801a5c98,'B',layout);h.write(0x80182e80+layout*0xa8,'4f',.1,.2,.3,.4)
                for i in range(4):h.write(GAME+0x520+i*0xb400+0x87e4,'H',timer if i==slot else 30+i*30)
                for i in range(181):h.write(SELF+0x5c+i*8,'2f',f32(i/200),f32(i/300))
                h.write(SELF+0x5fc,'4f',.01,.02,.03,.04);h.write(SELF+0x994,'I',127)
                h.compare('func_80061ACC',SELF,slot)
    for groups in (0,1,2,4):
        for red in (0,1):
            for roster in (0,1,3):
                fixture(h);h.write(GAME+0x514,'I',BASE+0xd0000);h.write(GAME+0x2d875,'B',groups)
                h.write(GAME+0x2d8a8,'I',red);h.write(0x801a5bfc,'I',red);h.write(SELF+0x770,'2I',0,0)
                for group in range(groups):
                    h.write(GAME+0x2d521+group*0x38,'B',roster)
                    for i in range(roster):
                        player=BASE+0x100000+group*0x40000+i*0x10000
                        h.write(GAME+0x2d528+group*0x38+i*4,'I',player)
                        h.write(player+0xb382,'2B',group,2 if i==1 else i);h.write(player+0x8743,'B',2)
                h.compare('Reset__4COSD',SELF)
    for mode in (0,1,2,3,255,0xffffffff):
        for widths in ((.1,.5,4.),(-1.,0.,float('inf')),(float('nan'),3.,2.)):
            fixture(h,widths=widths);h.write(SELF+0x10,'I',0x812d0010)
            h.write(GAME+0x2d894,'I',BASE+0xe0000);h.write(BASE+0xe0000,'2f',.75,.25)
            h.compare('InitialisePauseMenu__4COSDUc',SELF,mode)
    for deleting in (0,1,2,3,0xffffffff):
        fixture(h);h.compare('func_80013FC4',SELF,deleting)
    for fill in (0,0xa5,255):
        fixture(h);h.write(SELF,'1536B',*([fill]*1536));h.compare('func_80015A94',SELF)
    # Geometry wrappers and data are separate so selecting an arbitrary level
    # must address that level's three original layout records correctly.
    def level_fixture(h,current=0):
        fixture(h);h.write(SELF+0x1b1,'B',0);h.write(FRONTEND+0x5bd,'B',current)
        h.write(FRONTEND+0x56b,'B',2);h.write(FRONTEND+0x5bc,'B',2)
        h.write(FRONTEND+0x563,'B',1);h.write(FRONTEND+0x57a,'B',1)
        h.write(FRONTEND+0x560,'B',0);h.write(FRONTEND+0x577,'B',0)
        h.write(GAME+0x2d8c8,'I',0);h.write(0x801a5bb8,'13I',*([1]*13))
        for axis,offset in enumerate((0x74,0xa8,0xdc)):
            for level in range(13):
                wrapper=BASE+0xb0000+axis*0x2000+level*0x40;data=wrapper+0x1000
                h.write(SELF+offset+level*4,'I',wrapper);h.write(wrapper,'I',data)
                h.write(data,'f',f32(level*.01));h.write(data+0x10,'f',f32(.25+axis*.1+level*.02));h.write(data+0x2c,'f',f32(1+axis*.25))
        h.write(SELF+0x154,'f',.1);h.write(SELF+0x16c,'f',.2);h.write(SELF+0x184,'f',.3)
    for name in ('selectNextLevel__9FE_CLevelfff','func_80013C78'):
        for current in range(13):
            for campaign in (0,1):
                level_fixture(h,current);h.write(FRONTEND+0x5be,'B',0 if campaign else 1)
                h.compare(name,SELF,fargs=(.125,-.25,.375))
        level_fixture(h);h.write(SELF+0x1b1,'B',1);h.compare(name,SELF,fargs=(.125,-.25,.375))
        for current in (0,9,10,11,12):
            level_fixture(h,current);h.write(FRONTEND+0x5be,'B',1)
            h.write(FRONTEND+0x577,'B',1);h.write(0x801a5bb8,'13I',*[1 if i in (0,10,12) else 0 for i in range(13)])
            h.compare(name,SELF,fargs=(.125,-.25,.375))
    def screens(h,current=0,**env):
        fixture(h,**env);h.write(SELF,'I',current);h.write(SELF+0x5c,'3I',0,0,1)
        h.write(SELF+0x5e0,'I',4);h.write(SELF+0x5d8,'I',1);h.write(GAME+0x2d890,'I',BASE+0xf0000)
        h.write(0x801a5bf8,'I',0);h.write(0x801a5c15,'B',1)
        for i in range(22):
            obj=BASE+0x100000+i*0x80;vt=BASE+0x110000+i*0x80
            h.write(SELF+4+i*4,'I',obj);h.write(obj+0x1c,'I',vt)
            h.write(vt+0x28,'h',-8);h.write(vt+0x2c,'I',0x81080110)
            h.write(vt+0x30,'h',16);h.write(vt+0x34,'I',0x81080120)
    for current in (0,3,11):
        for next_screen in (0,3,4,11,14,20):
            screens(h,current,next_screen=next_screen);h.compare('func_80014FC4',SELF)
    for immediate in (0,1):
        for values in ([0,0],[0,200],[10,50],[255,255]):
            for previous in (4,12,16,7):
                screens(h,0,fade_values=values);h.write(SELF+0x5c,'3I',1,immediate,11);h.write(SELF+0x5e0,'I',previous)
                h.compare('func_80014FC4',SELF)
    for mode in (0,2,4,5,1):
        for level in (0,8):
            for opponent in (0,8):
                screens(h,0,next_screen=22,opponent=opponent);h.write(SELF+0x5be,'B',mode)
                h.write(FRONTEND+0x5bd,'B',level);h.write(FRONTEND+0x56b,'B',2)
                h.write(SELF+0x432,'B',4);h.write(SELF+0x25c+4*0x5e,'2B',9,2)
                for i in range(46):h.write(SELF+0x25e+4*0x5e+i,'B',i+1)
                h.compare('func_80014FC4',SELF)
    for fps in (40,50,60):
        for mode in (3,6,8):
            fixture(h);h.write(0x800fc960,'I',fps);h.write(SELF,'2f',.3,.6)
            h.write(SELF+0x22,'B',0);h.write(SELF+0x24,'H',(fps//12 if mode==8 else fps//4)-1)
            h.write(FRONTEND+0x5bd,'B',mode);h.compare('func_8007B378',SELF)
    fixture(h);h.write(SELF,'2f',.3,.6);h.write(SELF+0x22,'B',0);h.write(SELF+0x24,'H',0)
    h.write(FRONTEND+0x5bd,'B',3)
    for frame in range(40):h.compare('func_8007B378',SELF)
    for name in ('selectNextLevel__9FE_CLevelfff','func_80013C78'):
        level_fixture(h,5);h.write(FRONTEND+0x5be,'B',1)
        h.write(0x801a5bb8,'13I',*[1 if i==5 else 0 for i in range(13)])
        h.compare(name,SELF,fargs=(.125,-.25,.375))
        level_fixture(h,9);h.write(FRONTEND+0x5be,'B',1);h.write(FRONTEND+0x5bc,'B',4)
        for group in range(4):
            h.write(FRONTEND+0x563+group*0x17,'B',3);h.write(FRONTEND+0x560+group*0x17,'3B',0,group,0)
        h.compare(name,SELF,fargs=(.125,-.25,.375))
    for difficulty in (0,1,2,3):
        for engine_mode in (0,1):
            screens(h,0,next_screen=22);h.write(SELF+0x5be,'B',0)
            h.write(FRONTEND+0x5bd,'B',1);h.write(0x801a5c15,'B',difficulty);h.write(0x801a5bf8,'I',engine_mode)
            h.compare('func_80014FC4',SELF)
