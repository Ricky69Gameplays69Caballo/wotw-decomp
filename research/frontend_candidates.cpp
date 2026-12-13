// Original GTJE5L rev 0 frontend/audio/OSD recovery.
// Audio batch 01: event handles, instance controls and manager lifecycle.
// Driver/allocation/list services remain external original interfaces.
#include "types.h"
typedef double f64;
extern "C" void func_80010040(u32 language){*(volatile u8*)0x8010D138=(u8)language;*(volatile u8*)0x801A5C04=(u8)language;}
extern "C" u32 func_80010054(){return *(volatile u8*)0x8010D138<=5;}
extern "C" u32 func_8001006C(){return *(volatile u8*)0x8010D138;}
extern "C" void func_80010078(){((void (*)(u32))0x80010040)(0);}
extern "C" void StartFeSound__6CAudioi(void *self,u32 sound){
    u32 position[4],handle[2];((void (*)(void*,u32,u32))0x80082874)(position,0,16);
    ((void (*)(void*,void*,u32,u32,void*))0x8007B794)(handle,self,sound,0,position);
    ((void (*)(void*))0x8007C2F0)(handle);
}
extern "C" void *StartGenericSound__6CAudioi(void *handle,void *self,u32 sound){
    ((void (*)(void*,void*,u32,u32))0x8007B8AC)(handle,self,sound,((u8*)self)[0x1D]);return handle;
}
extern "C" void *StartCommentarySound__6CAudioi(void *handle,void *self,u32 sound){
    ((void (*)(void*,void*,u32,u32))0x8007B8AC)(handle,self,sound,((u8*)self)[0x1E]);return handle;
}

static f32 frontend_fmadds(f32 x,f32 scale,f32 offset);
static s32 frontend_trunc_word(f64 value);
static u8 *frontend_menu_state(){return (u8*)*(u32*)((u8*)*(volatile u32*)0x801A5B44+0x518);}
extern "C" u32 func_80017C70(void *self){
    u8 *p=(u8*)self;((void (*)(void*,u32))0x8001598C)(frontend_menu_state(),1);
    if(!((u32 (*)(void*))0x80015994)(frontend_menu_state())){
        u32 tick=*(u32*)(p+0x20)+1;*(u32*)(p+0x20)=tick;
        if(tick>=*(volatile u32*)0x800FC960*5){*(u32*)(p+0x20)=0;return 3;}
    }return 2;
}
extern "C" void func_80017CF4(void *self){
    u8 *p=(u8*)self,*fe=frontend_menu_state();u32 mode=fe[0x5BE];
    if(mode==0){
        ((void (*)(void*,u32,u32))0x80011420)(p+0x260,0x24,0x24);
        u32 level=((u32 (*)(u32))0x8002954C)(frontend_menu_state()[0x56B]);frontend_menu_state()[0x5BD]=(u8)level;*(u32*)(p+0x3EC)=0;
    }else{
        ((void (*)(void*,u32,u32))0x80011420)(p+0x260,0x4A,0x4B);frontend_menu_state()[0x5BF]=0;
        fe=frontend_menu_state();if((fe[0x560]||fe[0x577])&&(fe[0x5BD]==10||fe[0x5BD]==12))fe[0x5BD]=0;
    }
    *(u32*)(p+0x3F0)=0;u8 *game=(u8*)*(volatile u32*)0x801A5B44;fe=(u8*)*(u32*)(game+0x518);
    if(*(u32*)(fe+0x5D0)){
        if(!*(u32*)(game+0x2D8A0)){
            u8 *group=game+0x2D520+game[0x2CB]*0x38;bool found=false;u32 character=66,team=66;
            for(u8 i=0;i<group[1];i++){
                u8 *player=(u8*)*(u32*)(group+8+i*4);
                if(!player[0xB3EC]){character=player[0xB386];team=player[0xB385];found=true;}
            }
            if(found){
                game=(u8*)*(volatile u32*)0x801A5B44;bool teams=game[0x2D874]==game[0x2D875];u32 winner=teams?team:character;
                if(winner<4){const u32 teams_labels[4]={0x12,0x13,0xB1,0xB2};((void (*)(void*,u32))0x8001083C)(p+0x20,teams?teams_labels[winner]:0xCA+winner);}
                ((void (*)(void*,u32))0x80010844)(p+0x20,0xDE);*(u32*)(p+0x3F0)=1;*(u32*)(p+0x64)=1;
            }
        }
    }else *(u32*)(p+0x64)=0;
    fe=frontend_menu_state();u8 mask=0;
    for(u8 row=0;row<fe[0x5BC];row++){
        u8 *slot=fe+0x560+row*23;
        for(u8 i=0;i<slot[3];i++)if(slot[i]==0){u32 bit=slot[14+i]&63;u32 flag=bit<32?1u<<bit:0;mask=(u8)(mask|flag);}
    }
    game=(u8*)*(volatile u32*)0x801A5B44;((void (*)(void*,u32))0x80009190)(game+0x500,mask);((void (*)(void*))0x80012B9C)(p+0xAC);
}
extern "C" void func_80018038(void *self){
    u8 *p=(u8*)self;*(u32*)(p+0x3F0)=0;((void (*)(void*))0x80012D44)(p+0xAC);
    *(f32*)(p+0xEC)=*(volatile f32*)0x800F20D4;((void (*)(void*,u32,u32))0x80011420)(p+0x260,0x4A,0x4B);
    *(u32*)(p+0x18)=0;*(f32*)(p+0x5C)=*(volatile f32*)0x800F20D8;*(f32*)(p+0x60)=*(volatile f32*)0x800F20DC;
    ((void (*)(void*,f32))0x80010E74)(p+0x20,*(volatile f32*)0x800F20E0);((void (*)(void*,u32))0x8001084C)(p+0x20,1);
    *(u32*)(p+0x64)=0;*(u32*)(p+0x74)=0;const u32 children[3]={0x20,0xAC,0x260};
    for(u32 i=0;i<3;i++){
        u8 *vtable=(u8*)*(u32*)(p+0x1C);((void (*)(void*,void*))*(u32*)(vtable+0x3C))(p+*(s16*)(vtable+0x38),p+children[i]);
    }
}
extern "C" void func_8001812C(void *self){((void (*)(void*))0x800143B4)(self);}
extern "C" void func_8001814C(void *self){
    u32 mode=frontend_menu_state()[0x5BE];if(mode==4)return;
    if(mode==0){
        for(u8 row=0;row<2;row++){
            u8 *fe=frontend_menu_state();u32 value=((u32 (*)(u32,u32,u32))0x800295DC)(fe[0x56B+row*23],fe[0x5BD],0);
            frontend_menu_state()[0x568+row*23]=(u8)value;frontend_menu_state()[0x569+row*23]=0;
        }
    }else for(u8 row=0;row<2;row++){
        u8 *fe=frontend_menu_state();u32 character=fe[0x56B+row*23];fe[0x568+row*23]=*(volatile u8*)(0x801A5B48+character*6);
    }
}
static void frontend_menu_step(void *self,u32 player,bool previous){
    u8 *p=(u8*)self,*vtable=(u8*)*(u32*)(p+0x1C);u32 slot=previous?0x48:0x40;
    ((void (*)(void*,u32))*(u32*)(vtable+slot+4))(p+*(s16*)(vtable+slot),player);
}
extern "C" u32 func_8001780C(void *self){
    u8 *p=(u8*)self,*game=(u8*)*(volatile u32*)0x801A5B44;u32 controller=*(u32*)(game+0x4FC);
    ((void (*)(void*))0x80014408)(self);((void (*)(void*,u32))0x8001598C)(frontend_menu_state(),1);
    if(((u32 (*)())0x8001006C)()>5)((void (*)(u32))0x80010040)(0);
    const u32 choices[6]={0x30,0x170,0xD0,0x210,0x2B0,0x350};u32 language=0,selected=*(u32*)p;
    for(u32 i=1;i<6;i++)if(selected==(u32)(p+choices[i]))language=i;
    ((void (*)(u32))0x80010040)(language);u8 *choice=p+choices[language];
    *(f32*)(p+0x5B8)=*(f32*)(choice+0x3C);*(f32*)(p+0x5BC)=*(f32*)(choice+0x40);
    if(((u32 (*)(void*))0x80015994)(frontend_menu_state()))return 0;
    for(u32 player=0;player<4;player++){
        if(((u32 (*)(u32,u32,u32))0x8000650C)(controller,1,player)){
            game=(u8*)*(volatile u32*)0x801A5B44;((void (*)(u32,u32))0x8007AAAC)(*(u32*)(game+0x2D894),19);return 6;
        }
        if(((u32 (*)(u32,u32,u32))0x8000650C)(controller,4,player)){
            game=(u8*)*(volatile u32*)0x801A5B44;((void (*)(u32,u32))0x8007AAAC)(*(u32*)(game+0x2D894),5);frontend_menu_step(self,0,false);
        }
        if(((u32 (*)(u32,u32,u32))0x8000650C)(controller,3,player)){
            game=(u8*)*(volatile u32*)0x801A5B44;((void (*)(u32,u32))0x8007AAAC)(*(u32*)(game+0x2D894),5);frontend_menu_step(self,0,true);
        }
    }
    return 0;
}
extern "C" void func_80017A28(void *self){((void (*)(void*))0x800143B4)(self);}
extern "C" void func_80017A48(void *self){
    u8 *p=(u8*)self;u32 language=((u32 (*)())0x8001006C)();u8 *selected=p+0x30;
    if(language<=5){
        const u32 choices[6]={0x30,0x170,0xD0,0x210,0x2B0,0x350};selected=p+choices[language];
        *(f32*)(p+0x5B8)=*(f32*)(selected+0x3C);*(f32*)(p+0x5BC)=*(f32*)(selected+0x40);
    }
    u8 *vtable=(u8*)*(u32*)(p+0x1C);
    ((void (*)(void*,void*,u32))*(u32*)(vtable+0x54))(p+*(s16*)(vtable+0x50),selected,0);
}
extern "C" void func_80017B38(void *self){
    u8 *p=(u8*)self;const u32 labels[3]={0x24,0xB0,0x13C};
    for(u32 i=0;i<3;i++)((void (*)(void*,u32))0x8001083C)(p+labels[i],0x3E + i);
    f32 x=*(volatile f32*)0x800F20B4;
    *(f32*)(p+0x60)=x;*(f32*)(p+0x64)=*(volatile f32*)0x800F20B8;
    *(f32*)(p+0xF0)=*(volatile f32*)0x800F20BC;*(f32*)(p+0x17C)=*(volatile f32*)0x800F20C0;
    *(f32*)(p+0x178)=x;*(f32*)(p+0xEC)=x;
    for(u32 i=0;i<3;i++)((void (*)(void*,f32))0x80010E74)(p+labels[i],*(volatile f32*)0x800F20C4);
    for(u32 i=0;i<3;i++)((void (*)(void*,u32))0x8001084C)(p+labels[i],1);
    *(u32*)(p+0x20)=0;
    for(u32 i=0;i<3;i++){
        u8 *vtable=(u8*)*(u32*)(p+0x1C);((void (*)(void*,void*))*(u32*)(vtable+0x3C))(p+*(s16*)(vtable+0x38),p+labels[i]);
    }
}
extern "C" u32 func_80016FFC(void *self){
    u8 *p=(u8*)self,*game=(u8*)*(volatile u32*)0x801A5B44;u32 controller=*(u32*)(game+0x4FC);
    ((void (*)(void*,u32))0x8001598C)(frontend_menu_state(),1);((void (*)(void*))0x80014408)(self);
    *(u32*)(frontend_menu_state()+0x5DC)=1;u8 connected=0;
    if(((u32 (*)(u32,u32))0x800066C8)(controller,0))connected=1;
    if(((u32 (*)(u32,u32))0x800066C8)(controller,1))connected=(u8)(connected+1);
    if(connected!=2){
        for(u32 i=0;i<2;i++)if(*(u32*)(p+i*4)==(u32)(p+0x2F0))frontend_menu_step(self,i,true);
        *(u32*)(p+0x340)=1;*(u32*)(p+0x338)=0;
    }else{
        game=(u8*)*(volatile u32*)0x801A5B44;u8 *network=(u8*)*(u32*)(game+0x51C);bool enabled=*(u32*)(network+0xA4)!=0;
        *(u32*)(p+0x2A8)=enabled?1:0;*(u32*)(p+0x2B0)=enabled?0:1;
        *(u32*)(p+0x338)=enabled?1:0;*(u32*)(p+0x340)=enabled?0:1;
    }
    if(((u32 (*)(void*))0x80015994)(frontend_menu_state()))return 4;
    for(u32 player=0;player<4;player++){
        if(((u32 (*)(u32,u32))0x800068B8)(controller,player))((void (*)())0x80029ED8)();
        if(((u32 (*)())0x80029FF0)()==*(volatile u32*)0x800FC960*30){frontend_menu_state()[0x5BE]=5;return 22;}
        if(((u32 (*)(u32,u32,u32))0x8000650C)(controller,6,player))frontend_menu_step(self,player,false);
        if(((u32 (*)(u32,u32,u32))0x8000650C)(controller,5,player))frontend_menu_step(self,player,true);
        if(!((u32 (*)(u32,u32,u32))0x8000650C)(controller,1,player))continue;
        game=(u8*)*(volatile u32*)0x801A5B44;((void (*)(u32,u32))0x8007AAAC)(*(u32*)(game+0x2D894),19);
        u32 selected=*(u32*)p;u8 *fe=frontend_menu_state();
        if(selected==(u32)(p+0x20)){
            game=(u8*)*(volatile u32*)0x801A5B44;game[0x2C9]=3;*(u32*)(fe+0x5C4)=0;*(u32*)(fe+0x5C8)=0;
            fe[0x5C0]=0;fe[0x5BE]=0;*(u32*)(fe+0x5CC)=0;fe[0x5BC]=2;
            fe[0x571]=0;fe[0x574]=0;fe[0x588]=1;fe[0x58B]=1;fe[0x5BD]=0;return 10;
        }
        if(selected==(u32)(p+0x140)){
            *(u32*)(fe+0x5D0)=1;game=(u8*)*(volatile u32*)0x801A5B44;*(u32*)(game+0x2D8A0)=1;
            fe[0x5BD]=0;fe[0x5BE]=4;return 11;
        }
        if(selected==(u32)(p+0xB0)){*(u32*)(fe+0x5D0)=0;fe[0x5BD]=0;fe[0x5BE]=4;return 11;}
        if(selected==(u32)(p+0x380))return 6;
        if(selected==(u32)(p+0x1D0)){
            fe[0x5BE]=1;*(u32*)(fe+0x5CC)=0;fe[0x5BC]=2;
            const u32 offsets[12]={0x56B,0x568,0x56C,0x563,0x560,0x582,0x57F,0x583,0x57A,0x577,0x56E,0x585};
            const u8 values[12]={0,0,99,1,0,1,0,99,1,0,0,1};
            for(u32 i=0;i<12;i++)fe[offsets[i]]=values[i];return 14;
        }
        if(selected==(u32)(p+0x260)||selected==(u32)(p+0x2F0)){
            bool two=selected==(u32)(p+0x2F0);fe[0x5BE]=two?2:3;*(u32*)(fe+0x5CC)=1;fe[0x5BC]=2;
            const u32 offsets[16]={0x56B,0x568,0x56C,0x569,0x563,0x560,0x561,0x582,0x57F,0x583,0x580,0x57A,0x577,0x578,0x56E,0x56F};
            const u8 values[16]={0,0,1,0,2,0,0,0,0,1,0,2,0,0,0,0};
            for(u32 i=0;i<16;i++)fe[offsets[i]]=values[i];
            if(two){fe[0x56F]=1;return 15;}fe[0x585]=1;fe[0x586]=1;return 5;
        }
    }
    return 4;
}
extern "C" void func_80017674(void *self){
    u8 *p=(u8*)self,*game=(u8*)*(volatile u32*)0x801A5B44;
    f32 y=*(volatile f32*)0x800F209C;*(f32*)(p+0x250)=y;*(f32*)(p+0x24C)=*(volatile f32*)0x800F20A0;
    *(f32*)(p+0x70)=y;*(u16*)(p+0x2C)=3;*(f32*)(p+0x24)=*(volatile f32*)0x800F2094;
    *(f32*)(p+0x6C)=*(volatile f32*)0x800F2098;*(u32*)(p+0x20)=*(u32*)(game+0x514)+16;*(u32*)(p+0x28)=0;
    ((void (*)(void*,u32,u32))0x80010700)(p+0x30,*(u32*)(game+0x518)+0x468,0x800F2084);
    game=(u8*)*(volatile u32*)0x801A5B44;((void (*)(void*,u32,u32))0x80010700)(p+0x210,*(u32*)(game+0x518)+0x468,0x800F208C);
    f32 scale=*(volatile f32*)0x800F20A4;((void (*)(void*,f32,f32))0x8001034C)(p+0xA4,scale,scale);
    scale=*(volatile f32*)0x800F20A4;((void (*)(void*,f32,f32))0x8001034C)(p+0x284,scale,scale);
    ((void (*)(void*,u32,u32))0x80011420)(p+0x3F0,0x24,0x4B);
    *(f32*)(p+0x5B8)=*(f32*)(p+0x6C);*(f32*)(p+0x5BC)=*(f32*)(p+0x70);
    *(u32*)(p+0x434)=1;*(u32*)(p+0x438)=0;
    const u32 children[4]={0x57C,0x30,0x210,0x3F0};
    for(u32 i=0;i<4;i++){
        u8 *vtable=(u8*)*(u32*)(p+0x1C);((void (*)(void*,void*))*(u32*)(vtable+0x3C))(p+*(s16*)(vtable+0x38),p+children[i]);
    }
    u8 *vtable=(u8*)*(u32*)(p+0x1C);((void (*)(void*))*(u32*)(vtable+0x34))(p+*(s16*)(vtable+0x30));
}
extern "C" void *func_80016BA8(void *self){
    u8 *p=(u8*)self;((void (*)(void*))0x80013F80)(self);*(u32*)(p+0x1C)=0x80190CE0;
    for(u32 i=0;i<7;i++)((void (*)(void*))0x80010E88)(p+0x20+i*0x90);
    ((void (*)(void*))0x800112E4)(p+0x410);
    ((void (*)(void*,void*,u32))0x8001432C)(self,p+0x20,0);((void (*)(void*,void*,u32))0x8001432C)(self,p+0x20,1);
    return self;
}
extern "C" void func_80016C48(void *self){
    u8 *p=(u8*)self;((void (*)())0x80029ED8)();
    u8 *game=(u8*)*(volatile u32*)0x801A5B44,*network=(u8*)*(u32*)(game+0x51C);
    bool enabled=*(u32*)(network+0xA4)!=0;
    *(u32*)(p+0x2A8)=enabled?1:0;*(u32*)(p+0x2B0)=enabled?0:1;
    *(u32*)(p+0x338)=enabled?1:0;*(u32*)(p+0x340)=enabled?0:1;
    game=(u8*)*(volatile u32*)0x801A5B44;u32 controller=*(u32*)(game+0x4FC);u8 connected=0;
    if(((u32 (*)(u32,u32))0x800066C8)(controller,0))connected=1;
    if(((u32 (*)(u32,u32))0x800066C8)(controller,1))connected=(u8)(connected+1);
    if(connected!=2){
        for(u32 player=0;player<2;player++)if(*(u32*)(p+player*4)==(u32)(p+0x2F0)){
            u8 *vtable=(u8*)*(u32*)(p+0x1C);((void (*)(void*,u32))*(u32*)(vtable+0x4C))(p+*(s16*)(vtable+0x48),player);
        }
        *(u32*)(p+0x338)=0;*(u32*)(p+0x340)=1;
    }
    f32 scale=*(volatile f32*)(((u32 (*)())0x8001006C)()==3?0x800F2054:0x800F2058);
    const u32 order[7]={0x20,0x140,0xB0,0x1D0,0x260,0x2F0,0x380};
    for(u32 i=0;i<7;i++)((void (*)(void*,f32))0x80010E74)(p+order[i],scale);
}
extern "C" void func_80016DE8(void *self){
    u8 *p=(u8*)self;f32 x=*(volatile f32*)0x800F205C;
    const u32 labels[7]={0x1D,0xDC,0xDD,0x20,0x22,0x23,0x1E};
    const u32 ys[7]={0x800F2060,0x800F2064,0x800F2068,0x800F206C,0x800F2070,0x800F2074,0x800F206C};
    for(u32 i=0;i<7;i++){
        u8 *label=p+0x20+i*0x90;((void (*)(void*,u32))0x8001083C)(label,labels[i]);
        *(f32*)(label+0x3C)=x;*(f32*)(label+0x40)=*(volatile f32*)ys[i];
        ((void (*)(void*,u32))0x8001084C)(label,1);
    }
    ((void (*)(void*,u32,u32))0x80011420)(p+0x410,0x24,0x4B);*(u32*)(p+0x458)=0;
    const u32 children[5]={0x20,0xB0,0x140,0x380,0x410};
    for(u32 i=0;i<5;i++){
        u8 *vtable=(u8*)*(u32*)(p+0x1C);
        ((void (*)(void*,void*))*(u32*)(vtable+0x3C))(p+*(s16*)(vtable+0x38),p+children[i]);
    }
}
extern "C" void frontend_credits_body(void *self,u32 *color){
    u8 *p=(u8*)self;((void (*)(void*))0x800143B4)(self);
    f32 time=*(f32*)(p+0x1AC);s32 index=frontend_trunc_word((f64)time);
    f32 fraction=(f32)index-time;
    f32 step=*(volatile f32*)0x800F2020;
    f32 y=frontend_fmadds(fraction,step,*(volatile f32*)0x800F2024);
    for(u32 i=0;i<4;i++)color[i]=*(volatile u32*)(0x800F2008+i*4);
    *(u32*)(p+0x1B8)=(u32)color;
    while(index>=0&&y>=*(volatile f32*)0x800F2028){
        if(y>*(volatile f32*)0x800F202C){
            f32 alpha=*(volatile f32*)0x800F2024-y;alpha=alpha* *(volatile f32*)0x800F2030;alpha=alpha/ *(volatile f32*)0x800F2034;
            f64 boundary=*(volatile f64*)0x800F2038;
            color[3]=(f64)alpha>=boundary?((u32)frontend_trunc_word((f64)alpha-boundary)^0x80000000):(u32)frontend_trunc_word((f64)alpha);
        }else color[3]=127;
        if((u32)index<=282){
            bool heading=index==0;
            if(index>1){
                heading=*(volatile u8*)*(volatile u32*)(0x801738D0+(u32)(index-2)*4)==0
                    &&*(volatile u8*)*(volatile u32*)(0x801738D0+(u32)(index-1)*4)==0
                    &&*(volatile u8*)*(volatile u32*)(0x801738D0+(u32)(index+1)*4)==0;
            }
            *(f32*)(p+0x1B4)=heading?step:*(volatile f32*)0x800F2040;
            u32 text=*(volatile u32*)(0x801738D0+(u32)index*4);
            ((void (*)(void*,u32,...))0x800B48DC)(p+0x1B0,text,(f64)*(volatile f32*)0x800F2044,(f64)y);
        }
        y=y-step;index--;
    }
}
extern "C" __attribute__((naked)) void func_80016968(void *self){
    asm volatile("stwu 1,-112(1)\n\tmflr 0\n\tstw 0,116(1)\n\taddi 4,1,8\n\tbl frontend_credits_body\n\tlwz 0,116(1)\n\tmtlr 0\n\taddi 1,1,112\n\tblr");
}
extern "C" void frontend_code_render_body(void *self,u32 *color){
    u8 *p=(u8*)self;u8 text[32];
    for(u32 i=0;i<4;i++)color[i]=*(volatile u32*)(0x800F16F0+i*4);
    u8 *game=(u8*)*(volatile u32*)0x801A5B44;((void (*)(u32,u32))0x8000AF6C)(*(u32*)(game+0x514),1);
    game=(u8*)*(volatile u32*)0x801A5B44;((void (*)(u32,void*))0x8000AF7C)(*(u32*)(game+0x514),color);
    game=(u8*)*(volatile u32*)0x801A5B44;((void (*)(u32,f32))0x8000AF74)(*(u32*)(game+0x514),*(volatile f32*)0x800F1700);
    if(p[0x2F1]<=2){u32 labels[3]={0x6D,0x70,0x6F};((void (*)(void*,u32))0x8001083C)(p+0x20,labels[p[0x2F1]]);}
    for(u8 i=0;i<8;i++){
        ((void (*)(void*,void*))0x80082AD4)(text,p+0x2CC+i*4);game=(u8*)*(volatile u32*)0x801A5B44;
        f32 x=frontend_fmadds((f32)i,*(volatile f32*)0x800F1710,*(volatile f32*)0x800F1714);
        ((void (*)(u32,void*,...))0x8000B91C)(*(u32*)(game+0x514)+0x91C,text,(f64)x,(f64)*(volatile f32*)0x800F1718);
    }
    ((void (*)(void*))0x800143B4)(self);
}
extern "C" __attribute__((naked)) void func_80016454(void *self){
    asm volatile("stwu 1,-120(1)\n\tmflr 0\n\tstw 0,124(1)\n\taddi 4,1,40\n\tbl frontend_code_render_body\n\tlwz 0,124(1)\n\tmtlr 0\n\taddi 1,1,120\n\tblr");
}
extern "C" void func_800165D8(void *self){
    u8 *p=(u8*)self;f32 position=*(volatile f32*)0x800F174C;
    for(u32 i=0;i<4;i++){
        u8 *sprite=p+0x24+i*0x2C,*game=(u8*)*(volatile u32*)0x801A5B44;
        ((void (*)(void*,u32))0x800101B8)(sprite,*(u32*)(game+0x518)+0x468);
        *(u32*)(sprite+0x28)=(u32)(p+0xD4);*(f32*)(sprite+0x24)=position;*(f32*)(sprite+0x20)=position;
    }
    const u32 shaders[4]={0x800F172C,0x800F1734,0x800F173C,0x800F1744};
    for(u32 i=0;i<4;i++)((void (*)(void*,u32))0x800100CC)(p+0x24+i*0x2C,shaders[i]);
    *(u32*)(p+0xE4)=8;*(u32*)(p+0xDC)=128;p[0x20]=0;*(u32*)(p+0xE0)=0;*(u32*)(p+0xD4)=128;*(u32*)(p+0xD8)=128;
}
extern "C" void func_800166B4(void *self){
    u8 *p=(u8*)self;if(p[0x20]<=3)((void (*)(void*))0x80010108)(p+0x24+p[0x20]*0x2C);
}
extern "C" u32 func_800166F0(void *self){
    u8 *p=(u8*)self;u32 value=*(u32*)(p+0xE0)+*(u32*)(p+0xE4);*(u32*)(p+0xE0)=value;
    if(value>127){
        if(*(u32*)(p+0xE4))*(volatile u32*)0x801A5B28=((u32 (*)())0x80029FF0)()+(*(volatile u32*)0x800FC960>>1);
        *(u32*)(p+0xE4)=0;
    }
    if(*(u32*)(p+0xE0)==0){
        if(*(u32*)(p+0xE4))*(volatile u32*)0x801A5B28=((u32 (*)())0x80029FF0)()+(*(volatile u32*)0x800FC960>>1);
        *(u32*)(p+0xE4)=0;
    }
    if(((u32 (*)())0x80029FF0)()==*(volatile u32*)0x801A5B28){
        if(*(u32*)(p+0xE0)==128)*(u32*)(p+0xE4)=0xFFFFFFF8;
        else if(*(u32*)(p+0xE0)==0){
            *(u32*)(p+0xE4)=8;p[0x20]=(u8)(p[0x20]+1);if(p[0x20]==2)p[0x20]=3;
            if(p[0x20]>3)return 20;
        }
    }
    return 3;
}
extern "C" void func_80016804(void *self){
    u8 *p=(u8*)self;*(u32*)(p+0x1B8)=0;*(u16*)(p+0x1BC)=3;*(u32*)(p+0x1B0)=0;
    ((void (*)(void*,u32,u32))0x80011420)(p+0x20,0x4A,0x24);
    u8 *vtable=(u8*)*(u32*)(p+0x1C);((void (*)(void*,void*))*(u32*)(vtable+0x3C))(p+*(s16*)(vtable+0x38),p+0x20);
    vtable=(u8*)*(u32*)(p+0x1C);((void (*)(void*))*(u32*)(vtable+0x34))(p+*(s16*)(vtable+0x30));
}
extern "C" void func_80016888(void *self){
    u8 *p=(u8*)self;*(f32*)(p+0x1AC)=*(volatile f32*)0x800F1FFC;
    u8 *game=(u8*)*(volatile u32*)0x801A5B44;*(u32*)(p+0x1B0)=*(u32*)(game+0x514)+16;
}
extern "C" u32 func_800168AC(void *self){
    u8 *p=(u8*)self;f32 time=*(f32*)(p+0x1AC)+*(volatile f32*)0x800F2000;*(f32*)(p+0x1AC)=time;
    if(time>*(volatile f32*)0x800F2004)return 20;
    u8 *game=(u8*)*(volatile u32*)0x801A5B44,*controller=(u8*)*(u32*)(game+0x4FC);bool pressed=false;
    for(s32 player=0;player<*(s32*)(controller+8);player++){
        game=(u8*)*(volatile u32*)0x801A5B44;
        if(((u32 (*)(u32,u32,u32))0x8000650C)(*(u32*)(game+0x4FC),2,(u32)player))pressed=true;
        game=(u8*)*(volatile u32*)0x801A5B44;controller=(u8*)*(u32*)(game+0x4FC);
    }
    return pressed?6:21;
}

extern "C" u32 func_800295DC(u32 character,u32 costume,u32 allow_locked){
    u32 mapped=0;
    switch(character){
    case 0:if(costume==3)mapped=2;else if(costume==5)mapped=4;else if(costume==6)mapped=3;else if(costume==9)mapped=1;break;
    case 1:if(costume==3)mapped=3;else if(costume==4)mapped=2;else if(costume==5)mapped=4;else if(costume==6)mapped=1;break;
    case 2:if(costume==9)mapped=1;else if(costume==12)mapped=2;break;
    case 3:if(costume==2)mapped=1;else if(costume==6)mapped=2;break;
    case 4:if(costume==5)mapped=2;else if(costume==9)mapped=1;break;
    case 5:if(costume==4)mapped=1;else if(costume==9)mapped=2;break;
    }
    u32 base=0x801A5B48+character*6,count=*(volatile u8*)(base+5);bool owned=false;
    for(u8 i=0;i<count;i=(u8)(i+1))if(*(volatile u8*)(base+i)==mapped)owned=true;
    if(owned||allow_locked)return mapped;
    return *(volatile u8*)base;
}
extern "C" void func_80029B8C(u32 unlock){
    *(volatile u32*)0x801A5BF0=unlock?1:0;
    u32 source=unlock?0x80173E90:0x80173F60;
    u32 passes=unlock?1:2;
    for(u32 pass=0;pass<passes;pass++)for(u8 i=0;i<11;i++){
        u32 offset=i*6,first=*(volatile u32*)(source+offset);u16 second=*(volatile u16*)(source+offset+4);
        *(volatile u32*)(0x801A5B48+offset)=first;*(volatile u16*)(0x801A5B4C+offset)=second;
    }
}
extern "C" u32 func_8001609C(void *self){
    u8 *p=(u8*)self,*game=(u8*)*(volatile u32*)0x801A5B44;u32 controller=*(u32*)(game+0x4FC);
    ((void (*)(u32,u32))0x8001598C)(*(u32*)(game+0x518),1);
    game=(u8*)*(volatile u32*)0x801A5B44;
    if(((u32 (*)(u32))0x80015994)(*(u32*)(game+0x518)))return 19;
    for(u8 player=0;player<4;player++){
        if(((u32 (*)(u32,u32,u32))0x8000650C)(controller,6,player)){
            u8 *vtable=(u8*)*(u32*)(p+0x1C);((void (*)(void*,u32))*(u32*)(vtable+0x44))(p+*(s16*)(vtable+0x40),player);
        }
        if(((u32 (*)(u32,u32,u32))0x8000650C)(controller,5,player)){
            u8 *vtable=(u8*)*(u32*)(p+0x1C);((void (*)(void*,u32))*(u32*)(vtable+0x4C))(p+*(s16*)(vtable+0x48),player);
        }
        if(p[0x2F1]==0){
            if(*(u32*)p==(u32)(p+0x20)){
                bool buttons[4];bool any=false;
                for(u32 i=0;i<4;i++){buttons[i]=((u32 (*)(u32,u32,u32))0x8000650C)(controller,11+i,player)!=0;any=any||buttons[i];}
                if(any){
                    game=(u8*)*(volatile u32*)0x801A5B44;((void (*)(u32,u32))0x8007AAAC)(*(u32*)(game+0x2D894),0);
                    for(u32 i=0;i<4;i++)if(buttons[i]){
                        u32 source=0x800F16E0+i*4;u8 *entry=p+0x2CC+p[0x2F0]*4;
                        entry[2]=*(volatile u8*)(source+2);*(u16*)entry=*(volatile u16*)source;
                    }
                    p[0x2F0]=(u8)(p[0x2F0]+1);
                    if(p[0x2F0]>7){
                        p[0x2F0]=7;u32 matched=((u32 (*)(void*))0x80015F54)(self);p[0x2F1]=matched?1:2;
                        *(u32*)(p+0x2EC)=*(volatile u32*)0x800FC960*5;
                    }
                }
                if(((u32 (*)(u32,u32,u32))0x8000650C)(controller,3,player)){
                    game=(u8*)*(volatile u32*)0x801A5B44;((void (*)(u32,u32))0x8007AAAC)(*(u32*)(game+0x2D894),1);
                    if(p[0x2F0])p[0x2F0]=(u8)(p[0x2F0]-1);
                    *(u16*)(p+0x2CC+p[0x2F0]*4)=*(volatile u16*)0x800F16CC;
                }
            }
        }else if(p[0x2F1]<=2){
            u32 timer=*(u32*)(p+0x2EC);
            if(timer)*(u32*)(p+0x2EC)=timer-1;
            else{
                p[0x2F1]=0;*(u32*)(p+0x2EC)=0;
                for(u8 i=0;i<8;i++)*(u16*)(p+0x2CC+i*4)=*(volatile u16*)0x800F16CC;
                p[0x2F0]=0;
            }
        }
        if(*(u32*)p==(u32)(p+0xB0)&&((u32 (*)(u32,u32,u32))0x8000650C)(controller,1,player)){
            game=(u8*)*(volatile u32*)0x801A5B44;((void (*)(u32,u32))0x8007AAAC)(*(u32*)(game+0x2D894),19);return 6;
        }
    }
    return 19;
}

extern "C" void func_8001598C(void *self,u32 value){*(u32*)((u8*)self+0x258)=value;}
extern "C" u32 func_80015994(void *self){return *(u32*)((u8*)self+0x5C);}
extern "C" u32 func_80015F54(void *self){
    u8 code[32],*p=(u8*)self;
    for(u8 i=0;i<8;i++){
        if(!i)((void (*)(void*,void*))0x80082AD4)(code,p+0x2CC);
        else ((void (*)(void*,void*))0x8008299C)(code,p+0x2CC+i*4);
    }
    bool matched=false;u32 selected=0;
    for(u8 i=0;i<4;i++)if(((s32 (*)(void*,u32))0x80082A2C)(code,*(volatile u32*)(0x801738C0+i*4))==0){matched=true;selected=i;}
    if(matched){
        if(selected==0){u8 *game=(u8*)*(volatile u32*)0x801A5B44;*(u32*)(game+0x2D8BC)^=1;}
        else if(selected==1)((void (*)(u32))0x80029B8C)(1);
        else if(selected==2){((void (*)())0x80029AA0)();*(volatile u32*)0x801A5BFC=1;}
        else if(selected==3)matched=false;
    }
    return matched;
}
extern "C" u32 SAVE_GetNextLevelInProgression__FUc(u32 character){
    u8 *game=(u8*)*(volatile u32*)0x801A5B44,*fe=(u8*)*(u32*)(game+0x518);
    return *(volatile u8*)(0x80174030+character*16+fe[0x5C0]*3);
}
// 0x80029518: fetch the per-character progression entry for the active level
// slot. This variant selects the third byte in each level/opponent triple.
extern "C" u32 func_80029518(u32 character){
    u8 *game=(u8*)*(volatile u32*)0x801A5B44,*fe=(u8*)*(u32*)(game+0x518);
    return *(volatile u8*)(0x80174032+character*16+fe[0x5C0]*3);
}
extern "C" u32 SAVE_GetNextOpponentFromLevel__FUcUc(u32 character,u32 level){
    for(u8 i=0;i<5;i++)if(*(volatile u8*)(0x80174030+character*16+i*3)==level)return *(volatile u8*)(0x80174031+character*16+i*3);
    return 0;
}
extern "C" u32 SAVE_IsLevelAvailableInProgression__FUcUc(u32 character,u32 level){
    u8 *game=(u8*)*(volatile u32*)0x801A5B44,*fe=(u8*)*(u32*)(game+0x518);u32 last=fe[0x5C0],found=0;
    u8 i=0;do{if(*(volatile u8*)(0x80174030+character*16+i*3)==level)found=1;i=(u8)(i+1);}while(i<=last);
    return found;
}
extern "C" u32 SAVE_GetUnlockedCharacter__FUc(u32 character){return *(volatile u8*)(0x8017403F+character*16);}
extern "C" u32 SAVE_IsCostumeUnlocked__FUcUc(u32 character,u32 costume){
    u32 value=((u32 (*)(u32,u32,u32))0x800295DC)(character,costume,1),found=0;
    u32 base=0x801A5B48+character*6,count=*(volatile u8*)(base+5);
    for(u8 i=0;i<count;i=(u8)(i+1))if(*(volatile u8*)(base+i)==value)found=1;
    return found;
}
extern "C" u32 SAVE_UnlockCostume__FUcUc(u32 character,u32 costume){
    u32 base=0x801A5B48+character*6,count=*(volatile u8*)(base+5);
    u32 value=((u32 (*)(u32,u32,u32))0x800295DC)(character,costume,1);
    u32 present=((u32 (*)(u32,u32))0x80029A24)(character,costume);
    if(!present){*(volatile u8*)(base+count)=(u8)value;*(volatile u8*)(base+5)=(u8)(*(volatile u8*)(base+5)+1);}
    return present^1;
}
extern "C" void SAVE_UpdateProgression__FUc(u32 character){
    u8 *game=(u8*)*(volatile u32*)0x801A5B44,*fe=(u8*)*(u32*)(game+0x518);
    if(fe[0x5BE]||(u32)(character-8)<=1)return;
    *(u32*)(game+0x2D8B8)=*(u32*)(fe+0x5D4)!=0;
    game=(u8*)*(volatile u32*)0x801A5B44;fe=(u8*)*(u32*)(game+0x518);
    if(fe[0x5C0]==4){
        *(u32*)(fe+0x5C4)=1;u32 unlocked=*(volatile u8*)(0x8017403F+character*16);
        *(u32*)(fe+0x5C8)=*(volatile u32*)(0x801A5B8C+unlocked*4)==0;
        *(volatile u32*)(0x801A5B8C+unlocked*4)=1;
        if(*(volatile u32*)0x801A5BB0&&*(volatile u32*)0x801A5BAC){
            *(volatile u32*)0x801A5BE8=1;*(volatile u32*)0x801A5BFC=1;*(volatile u32*)0x801A5BE0=1;
            u8 slot=*(volatile u8*)0x801A5B59;
            if(!((u32 (*)(u32,u32))0x80029A24)(2,12)){
                *(volatile u8*)(0x801A5B54+slot)=2;*(volatile u8*)0x801A5B59=(u8)(*(volatile u8*)0x801A5B59+1);
            }
        }
        u8 total=0;for(u8 i=0;i<11;i++)if(*(volatile u32*)(0x801A5B8C+i*4))total=(u8)(total+1);
        if(total>3)*(volatile u32*)0x801A5BEC=1;
    }else{
        fe[0x5C0]=(u8)(fe[0x5C0]+1);game=(u8*)*(volatile u32*)0x801A5B44;fe=(u8*)*(u32*)(game+0x518);
        if(fe[0x5C0]>4)fe[0x5C0]=4;
        u32 next=((u32 (*)(u32))0x8002954C)(character);*(volatile u32*)(0x801A5BB8+next*4)=1;
    }
}
extern "C" void func_80029AA0(){
    *(volatile u32*)0x801A5BEC=1;
    for(u32 i=0;i<13;i++)*(volatile u32*)(0x801A5BB8+i*4)=*(volatile u32*)(0x80173F00+i*4);
    for(u32 i=0;i<11;i++)*(volatile u32*)(0x801A5B8C+i*4)=*(volatile u32*)(0x80173ED4+i*4);
}
extern "C" void func_80029B14(){
    for(u32 i=0;i<52;i++)*(volatile u32*)(0x801A5B48+i*4)=*(volatile u32*)(0x80173F60+i*4);
}

// Batch 09: level-preview geometry and the pause-highlight animation.
extern "C" void SetSky__9FE_CLevelb(void *self,u32 immediate){
    u8 *p=(u8*)self,*game=(u8*)*(volatile u32*)0x801A5B44,*fe=(u8*)*(u32*)(game+0x518);
    u32 from=0,to;
    if(immediate){to=*(volatile u8*)(0x80173790+fe[0x5BD]);*(u32*)(p+0x1A8)=1;}
    else{to=*(volatile u8*)(0x80173790+p[0x1B2]);from=*(volatile u8*)(0x80173790+fe[0x5BD]);*(u32*)(p+0x1A8)=30;}
    if(from==to){*(u32*)(p+0x1AC)=0;*(u32*)(p+0x1A8)=0;return;}
    u32 target=*(volatile u32*)(0x8017379C+to*4),origin=*(volatile u32*)(0x8017379C+from*4);
    *(s32*)(p+0x1AC)=(s32)(target-origin)/(s32)*(u32*)(p+0x1A8);
}
extern "C" void func_80012D44(void *self){
    u8 *p=(u8*)self,*game=(u8*)*(volatile u32*)0x801A5B44,*fe=(u8*)*(u32*)(game+0x518);
    u32 index=((u32 (*)(void*,u32))0x800B6CC8)(fe+0x438,0x800F14B0);
    game=(u8*)*(volatile u32*)0x801A5B44;fe=(u8*)*(u32*)(game+0x518);
    *(u32*)(p+0x144)=*(u32*)(fe+0x440)+index*0x9C;
    for(u32 i=0;i<13;i++){
        const u32 names[4]={0x801737F6,0x80173837,0x80173878,0x801737B5};
        const u32 targets[4]={0x74,0xA8,0xDC,0x110};
        for(u32 part=0;part<4;part++){
            game=(u8*)*(volatile u32*)0x801A5B44;fe=(u8*)*(u32*)(game+0x518);
            index=((u32 (*)(void*,u32))0x800B6CC8)(fe+0x438,names[part]+i*5);
            game=(u8*)*(volatile u32*)0x801A5B44;fe=(u8*)*(u32*)(game+0x518);
            u32 geometry=*(u32*)(fe+0x440)+index*0x9C;*(u32*)(p+targets[part]+i*4)=geometry;
            if(part==3)((void (*)(void*,u32,u32))0x800B1F58)(fe+0x438,geometry,0);
        }
    }
}
extern "C" void func_80012B9C(void *self){
    u8 *p=(u8*)self;u32 iterator[16];u32 zero[3];
    p[0x1B0]=0;p[0x1B1]=0;*(f32*)(p+0x1A0)=*(volatile f32*)0x800F14A8;*(f32*)(p+0x19C)=*(volatile f32*)0x800F14AC;
    ((void (*)(u32,void*,u32))0x800B1B00)(*(u32*)(p+0x144),iterator,4);
    while(((u32 (*)(void*))0x800B1EC4)(iterator)){
        u8 *vertices=(u8*)iterator[14];
        for(u32 i=0;i<iterator[13];i++){
            s32 shift=*(s32*)(p+0x1A4)>>1;
            *(u16*)(vertices+i*4+2)=(u16)((u32)*(u16*)(vertices+i*4+2)-(u32)shift);
        }
    }
    *(u32*)(p+0x1A4)=0;((void (*)(void*,u32))0x800138D0)(self,1);((void (*)(void*))0x80012E94)(self);
    ((void (*)(void*,u32,u32))0x80082874)(zero,0,12);
    const u32 offsets[6]={0x148,0x160,0x178,0x154,0x16C,0x184};
    for(u32 j=0;j<6;j++)for(u32 i=0;i<3;i++)*(u32*)(p+offsets[j]+i*4)=zero[i];
    for(u32 i=0;i<13;i++){
        u8 *game=(u8*)*(volatile u32*)0x801A5B44,*fe=(u8*)*(u32*)(game+0x518);
        ((void (*)(void*,u32,u32))0x800B1F58)(fe+0x438,*(u32*)(p+0x110+i*4),0);
    }
    u8 *game=(u8*)*(volatile u32*)0x801A5B44,*fe=(u8*)*(u32*)(game+0x518);
    ((void (*)(void*,u32,u32))0x800B1F58)(fe+0x438,*(u32*)(p+0x110+fe[0x5BD]*4),127);p[0x1B0]=127;
}
extern "C" void func_800627FC(void *self){
    u8 *p=(u8*)self;u32 state=p[0x20];
    if(state==0){
        f32 width=*(f32*)(p+0x7E0+p[0x77E]*4);bool rising=*(u32*)(p+0x24)!=0;
        u8 tick=(u8)(p[0x22]+(rising?1:-1));p[0x22]=tick;
        f32 phase=(f32)tick* *(volatile f32*)0x800F5750;
        phase=phase/ *(volatile f32*)(rising?0x800F5754:0x800F5760);phase=phase+*(volatile f32*)0x800F5758;
        *(f32*)(p+0x7D0)=phase* *(volatile f32*)0x800F575C;*(f32*)(p+0x7CC)=width*phase;
        if(rising&&tick==15){*(u32*)(p+0x24)=0;p[0x22]=26;}
        else if(!rising&&tick==0)*(u32*)(p+0x24)=1;
    }else if(state==1||state==2){
        u8 tick=p[0x21];
        if(state==1&&tick==5){
            *(u32*)(p+0x24)=1;*(f32*)(p+0x7CC)=*(f32*)(p+0x7E0+p[0x77E]*4);
            *(f32*)(p+0x7D0)=*(volatile f32*)0x800F575C;p[0x22]=0;p[0x20]=0;return;
        }
        if(state==2&&tick==0){p[0x20]=1;*(f32*)(p+0x7D0)=*(volatile f32*)0x800F5768;*(f32*)(p+0x7CC)=*(volatile f32*)0x800F5768;return;}
        f32 scale=(f32)tick* *(volatile f32*)0x800F575C;scale=scale/ *(volatile f32*)0x800F5764;
        *(f32*)(p+0x7D0)=scale;p[0x21]=(u8)(tick+(state==1?1:-1));
        f32 width=*(f32*)(p+0x7E0+p[0x77E]*4)*(f32)tick;*(f32*)(p+0x7CC)=width/ *(volatile f32*)0x800F5764;
    }
}

// Batch 08: frontend option cycling and character-choice controls.
extern "C" void func_80011644(void *self){
    u8 *p=(u8*)self;*(u32*)(p+0x2B8)=1;
    for(u32 i=0;i<6;i++){
        u8 *sprite=p+0x74+i*0x2C,*game=(u8*)*(volatile u32*)0x801A5B44;
        ((void (*)(void*,u32))0x800101B8)(sprite,*(u32*)(game+0x518)+0x468);
        ((void (*)(void*,u32))0x800100CC)(sprite,0x800F13C0);
        f32 scale=*(volatile f32*)0x800F13C8;((void (*)(void*,f32,f32))0x8001034C)(sprite,scale,scale);
        *(u32*)(p+0x294)=63;*(u32*)(p+0x298)=97;*(u32*)(p+0x29C)=214;*(u32*)(p+0x2A0)=127;
        *(u32*)(p+0x2A4)=241;*(u32*)(p+0x2A8)=109;*(u32*)(p+0x2AC)=36;*(u32*)(p+0x2B0)=127;
    }
}
extern "C" void func_8001170C(void *self){((void (*)(void*,u32))0x80011730)(self,0);}
extern "C" void *func_80011D70(void *self){
    u8 *p=(u8*)self;((void (*)(void*))0x800105A0)(self);*(u32*)(p+0x70)=0x80190AB0;
    for(u32 i=0;i<5;i++)((void (*)(void*))0x8001009C)(p+0x74+i*0x2C);
    ((void (*)(void*))0x80010F4C)(p+0x150);return self;
}
extern "C" void func_80011DD4(void *self){
    u8 *p=(u8*)self;*(u32*)(p+0x44)=0;p[0x73A]=0;
    f32 scale=*(volatile f32*)0x800F143C;((void (*)(void*,f32,f32))0x80011284)(p+0x150,scale,scale);
    *(f32*)(p+0x728)=*(volatile f32*)0x800F1440;*(f32*)(p+0x72C)=*(volatile f32*)0x800F143C;
    *(f32*)(p+0x730)=*(volatile f32*)0x800F1444;*(u32*)(p+0x73C)=0;*(u32*)(p+0x724)=0;*(u32*)(p+0x734)=0;
    u8 *game=(u8*)*(volatile u32*)0x801A5B44,*fe=(u8*)*(u32*)(game+0x518);p[0x739]=fe[0x56B+p[0x738]*23];
}
extern "C" u32 func_8001210C(void *self,u32 choice){
    u8 kind=((u8*)self)[0x739];
    switch(kind){
    case 0:if(choice==1)return 7;if(choice==2)return 6;if(choice==3)return 1;if(choice==4)return 0;break;
    case 1:if(choice==1)return 1;if(choice==2)return 2;if(choice==3)return 6;if(choice==4)return 0;break;
    case 2:if(choice==1)return 7;if(choice==2)return 3;break;
    case 3:if(choice==1)return 5;if(choice==2)return 1;break;
    case 4:if(choice==1)return 8;if(choice==2)return 0;break;
    case 5:if(choice==1)return 2;if(choice==2)return 7;break;
    }return 4;
}
extern "C" void func_80012210(void *self){
    if(*(u32*)((u8*)self+0x44))((void (*)(void*))0x80011194)((u8*)self+0x150);
}
extern "C" void func_80012240(void *self){
    u8 *p=(u8*)self;
    if(p[0x73A])p[0x73A]=(u8)(p[0x73A]-1);
    else{
        u8 *game=(u8*)*(volatile u32*)0x801A5B44,*fe=(u8*)*(u32*)(game+0x518);
        p[0x739]=fe[0x56B+p[0x738]*23];p[0x73A]=(u8)(*(volatile u8*)(0x801A5B4D+p[0x739]*6)-1);
    }
    u8 *game=(u8*)*(volatile u32*)0x801A5B44;((void (*)(u32,u32))0x8007AAAC)(*(u32*)(game+0x2D894),0);
}
extern "C" void func_800122CC(void *self){
    u8 *p=(u8*)self,*game=(u8*)*(volatile u32*)0x801A5B44,*fe=(u8*)*(u32*)(game+0x518);
    p[0x739]=fe[0x56B+p[0x738]*23];s32 last=(s32)*(volatile u8*)(0x801A5B4D+p[0x739]*6)-1;
    p[0x73A]=(s32)p[0x73A]<last?(u8)(p[0x73A]+1):0;
    game=(u8*)*(volatile u32*)0x801A5B44;((void (*)(u32,u32))0x8007AAAC)(*(u32*)(game+0x2D894),0);
}
extern "C" void func_80012358(void *self){
    u8 *p=(u8*)self,*game=(u8*)*(volatile u32*)0x801A5B44,*fe=(u8*)*(u32*)(game+0x518);
    u32 row=p[0x738]*23,index=p[0x73A];p[0x739]=fe[0x56B+row];
    game=(u8*)*(volatile u32*)0x801A5B44;fe=(u8*)*(u32*)(game+0x518);
    fe[0x568+row]=*(volatile u8*)(0x801A5B48+p[0x739]*6+index);
}
extern "C" void *func_800123B4(void *self){
    u8 *p=(u8*)self;((void (*)(void*))0x800105A0)(self);*(u32*)(p+0x70)=0x80190AE0;
    for(u32 i=0;i<11;i++)((void (*)(void*))0x8001009C)(p+0x74+i*0x2C);
    ((void (*)(void*))0x80010F4C)(p+0x308);p[0x8EE]=4;
    ((void (*)(void*,u32))0x80012B50)(self,0);*(u32*)(p+0x48)=1;return self;
}
extern "C" void func_800127E8(void *self,f32 x,f32 y){
    u8 *p=(u8*)self;*(f32*)(p+0x8D0)=x;*(f32*)(p+0x8D4)=y;
    f32 divisor=*(volatile f32*)0x800F1488,factor=*(volatile f32*)0x800F148C;
    f32 dx=x/divisor,dy=y/divisor;dx=dx*factor;dy=dy*factor;dx=x-dx;dy=y-dy;
    for(u32 i=0;i<11;i++){
        *(f32*)(p+0x8E4)=dx;*(f32*)(p+0x8E8)=dy;((void (*)(void*,f32,f32))0x8001034C)(p+0x74+i*0x2C,dx,dy);
    }
    ((void (*)(void*,f32,f32))0x80011284)(p+0x308,*(f32*)(p+0x8D0),*(f32*)(p+0x8D4));
}
static void frontend_cycle_character(void *self,u32 row,u32 column,bool forward){
    u8 *p=(u8*)self;u32 offset=row*23+column;bool forbidden=false;
    for(;;){
        u8 *game=(u8*)*(volatile u32*)0x801A5B44,*fe=(u8*)*(u32*)(game+0x518);u8 *selected=fe+0x56B+offset;
        if(forward){*selected=(u8)(*selected+1);if(*selected>10)*selected=0;}
        else{if(*selected==0)*selected=11;*selected=(u8)(*selected-1);}
        game=(u8*)*(volatile u32*)0x801A5B44;fe=(u8*)*(u32*)(game+0x518);
        u32 permitted=*(volatile u32*)(0x801A5B8C+fe[0x56B+offset]*4);
        if(fe[0x5BE]==0)forbidden=(u32)((u32)fe[0x56B]-8)<=1;
        if(permitted&&!forbidden)break;
    }
    u8 *game=(u8*)*(volatile u32*)0x801A5B44,*fe=(u8*)*(u32*)(game+0x518);p[0x8ED]=fe[0x56B+offset];
    ((void (*)(u32,u32))0x8007AAAC)(*(u32*)(game+0x2D894),4);
}
extern "C" void func_8001288C(void *self,u32 row,u32 column){frontend_cycle_character(self,row,column,true);}
extern "C" void func_80012988(void *self,u32 row,u32 column){frontend_cycle_character(self,row,column,false);}
extern "C" void func_80012A88(void *self,u32 selected){
    u8 *p=(u8*)self;for(u32 i=0;i<11;i++)*(u32*)(*(u32*)(p+0x9C+i*0x2C)+12)=0;
    *(u32*)(*(u32*)(p+0x9C+selected*0x2C)+12)=128;
}
extern "C" void func_80012AD0(void *self,u32 state){
    u8 *p=(u8*)self;((void (*)(void*,f32,f32))0x80011284)(p+0x308,*(f32*)(p+0x8D0),*(f32*)(p+0x8D4));
    if(state==1){*(f32*)(p+0x8E0)=*(volatile f32*)0x800F1490;*(f32*)(p+0x8DC)=*(volatile f32*)0x800F1494;*(f32*)(p+0x8D8)=*(volatile f32*)0x800F1498;}
    *(u32*)(p+0x8CC)=state;
}
extern "C" void *func_80012B58(void *self){
    u8 *p=(u8*)self;((void (*)(void*))0x800105A0)(self);*(u32*)(p+0x1A4)=0;*(u32*)(p+0x70)=0x80190B10;return self;
}

// Batch 07: bitmap, label, sparkle and paired-label controls.
extern "C" void func_80010700(void *self,void *gds,u8 *shader){
    u8 *sprite=(u8*)self+0x74;
    ((void (*)(void*,void*))0x800101B8)(sprite,gds);
    ((void (*)(void*,u8*))0x800100CC)(sprite,shader);
}
extern "C" void func_80010740(void *self){
    u8 *p=(u8*)self;if(!*(u32*)(p+0x44))return;
    *(f32*)(p+0x94)=*(f32*)(p+0x3C);*(f32*)(p+0x98)=*(f32*)(p+0x40);
    ((void (*)(void*))0x80010108)(p+0x74);
}
extern "C" void *__9FE_CLabel(void *self){
    u8 *p=(u8*)self;((void (*)(void*))0x800105A0)(self);
    u8 *game=(u8*)*(volatile u32*)0x801A5B44;*(u32*)(p+0x70)=0x80190A20;
    *(u32*)(p+0x80)=*(u32*)(game+0x514)+0x91C;*(u32*)(p+0x84)=1;
    *(f32*)(p+0x74)=*(volatile f32*)0x800F1308;*(f32*)(p+0x78)=*(volatile f32*)0x800F130C;
    *(u16*)(p+0x7C)=0;p[0x8A]=0x24;*(u32*)(p+0x48)=0;*(u32*)(p+0x54)=0;return self;
}
extern "C" void func_8001080C(void *self,u32 flags){
    *(u32*)((u8*)self+0x70)=0x80190A20;((void (*)(void*,u32))0x80010620)(self,flags);
}
extern "C" void *func_80010E88(void *self){
    u8 *p=(u8*)self;((void (*)(void*))0x80010784)(self);*(u32*)(p+0x70)=0x801909F0;
    *(u32*)(p+0x84)=1;p[0x8C]=0;*(u32*)(p+0x48)=1;*(u32*)(p+0x4C)=0;return self;
}
extern "C" void frontend_special_label_body(void *self,u32 *color){
    for(u32 i=0;i<4;i++)color[i]=*(volatile u32*)(0x800F136C+i*4);
    u8 *game=(u8*)*(volatile u32*)0x801A5B44;
    ((void (*)(u32,void*))0x8000AF7C)(*(u32*)(game+0x514),color);
    ((void (*)(void*))0x8001085C)(self);
}
extern "C" __attribute__((naked)) void func_80010EDC(void *self){
    asm volatile("stwu 1,-32(1)\n\tmflr 0\n\tstw 0,36(1)\n\taddi 4,1,8\n\tbl frontend_special_label_body\n\tlwz 0,36(1)\n\tmtlr 0\n\taddi 1,1,32\n\tblr");
}
extern "C" void *func_80010F4C(void *self){
    u8 *p=(u8*)self;((void (*)(void*))0x800105A0)(self);*(u32*)(p+0x70)=0x801909C0;
    for(u32 i=0;i<20;i++)((void (*)(void*))0x8001009C)(p+0x114+i*0x2C);
    *(u32*)(p+0x48)=0;
    for(u32 i=0;i<20;i++){
        u8 *sprite=p+0x114+i*0x2C;u8 *game=(u8*)*(volatile u32*)0x801A5B44;
        ((void (*)(void*,u32))0x800101B8)(sprite,*(u32*)(game+0x518)+0x468);
        u32 shader=*(volatile u32*)0x801A5BFC?0x800F137C:0x800F1384;
        ((void (*)(void*,u32))0x800100CC)(sprite,shader);
        u32 *color=(u32*)(p+0x484+i*16);*(u32*)(sprite+0x28)=(u32)color;
        color[0]=128;color[1]=128;color[2]=128;
        color[3]=((u32 (*)(s32,s32))0x80004C18)(0,128);
        *(u32*)(p+0x74+i*4)=((u32 (*)(s32,s32))0x80004C18)(0,359);
        u32 step;do{step=((u32 (*)(s32,s32))0x80004C18)(-1,1);*(u32*)(p+0xC4+i*4)=step;}while(!step);
    }
    return self;
}
extern "C" void func_80011094(void *self){
    u8 *p=(u8*)self;if(!*(u32*)(p+0x44))return;
    for(u32 i=0;i<20;i++){
        u8 *sprite=p+0x114+i*0x2C;
        *(f32*)(sprite+0x20)=*(f32*)(p+0x3C);*(f32*)(sprite+0x24)=*(f32*)(p+0x40);
        u32 shader=*(volatile u32*)0x801A5BFC?0x800F137C:0x800F1384;
        ((void (*)(void*,u32))0x800100CC)(sprite,shader);
        u32 angle=*(u32*)(p+0x74+i*4);
        ((void (*)(f32,f32,f32,f32))0x800B41FC)(*(volatile f32*)(0x800FB660+angle*4),*(volatile f32*)(0x800FBC00+angle*4),*(f32*)(p+0x3C),*(f32*)(p+0x40));
        ((void (*)(void*))0x80010108)(sprite);
    }
    f32 zero=*(volatile f32*)0x800F138C;((void (*)(f32,f32,f32,f32))0x800B41FC)(zero,zero,zero,zero);
}
extern "C" void func_80011194(void *self){
    u8 *p=(u8*)self;
    for(u32 i=0;i<20;i++){
        u32 shader=*(volatile u32*)0x801A5BFC?0x800F137C:0x800F1384;
        ((void (*)(void*,u32))0x800100CC)(p+0x114+i*0x2C,shader);
        u32 *alpha=(u32*)(p+0x490+i*16),*step=(u32*)(p+0xC4+i*4);
        *alpha=*alpha+*step;
        if(*alpha>127){*alpha=128;*step=0-*step;}
        if(*alpha==0){*step=0-*step;*(u32*)(p+0x74+i*4)=((u32 (*)(s32,s32))0x80004C18)(0,359);}
    }
}
extern "C" void func_80011284(void *self,f32 x,f32 y){
    for(u32 i=0;i<20;i++)((void (*)(void*,f32,f32))0x8001034C)((u8*)self+0x114+i*0x2C,x,y);
}
extern "C" void *func_800112E4(void *self){
    u8 *p=(u8*)self,*a=p+0x74,*b=p+0x100;
    ((void (*)(void*))0x800105A0)(self);*(u32*)(p+0x70)=0x80190990;
    ((void (*)(void*))0x80010784)(a);((void (*)(void*))0x80010784)(b);
    ((void (*)(void*,u32))0x8001083C)(a,0x24);((void (*)(void*,u32))0x8001083C)(b,0x24);
    f32 zero=*(volatile f32*)0x800F1394;*(f32*)(p+0xB4)=zero;*(f32*)(p+0xB0)=*(volatile f32*)0x800F1390;
    ((void (*)(void*,f32))0x80010E74)(a,*(volatile f32*)0x800F1398);
    ((void (*)(void*,u32))0x8001084C)(a,0);
    *(f32*)(p+0x140)=zero;*(f32*)(p+0x13C)=zero;
    ((void (*)(void*,f32))0x80010E74)(b,*(volatile f32*)0x800F1398);
    ((void (*)(void*,u32))0x8001084C)(b,4);
    *(u32*)(p+0xD0)=128;*(u32*)(p+0xD4)=127;*(u32*)(p+0x164)=128;*(u32*)(p+0xD8)=128;
    *(u32*)(p+0x158)=128;*(u32*)(p+0xCC)=128;*(u32*)(p+0x15C)=128;*(u32*)(p+0x160)=127;
    *(f32*)(p+0x140)=*(volatile f32*)0x800F139C;*(f32*)(p+0xB4)=*(volatile f32*)0x800F139C;
    ((void (*)(void*))0x800113EC)(self);return self;
}
extern "C" void func_800113EC(void *self){
    u8 *p=(u8*)self;*(u32*)(p+0x44)=1;*(u32*)(p+0x48)=0;*(u32*)(p+0x60)=128;
    *(u32*)(p+0xD8)=127;*(u32*)(p+0x64)=128;*(u32*)(p+0x58)=128;*(u32*)(p+0x5C)=128;*(u32*)(p+0x164)=127;
}
extern "C" void func_80011420(void *self,u32 first,u32 second){
    ((void (*)(void*,u32))0x8001083C)((u8*)self+0x74,first);
    ((void (*)(void*,u32))0x8001083C)((u8*)self+0x100,second);
}
extern "C" void func_80011464(void *self){
    u8 *p=(u8*)self;if(!*(u32*)(p+0x44))return;
    ((void (*)(void*))0x8001085C)(p+0x74);((void (*)(void*))0x8001085C)(p+0x100);
}
extern "C" void func_800114A8(void *self){
    u8 *p=(u8*)self;
    ((void (*)(f32,f32,f32,f32))0x800B41FC)(*(volatile f32*)0x800FB680,*(volatile f32*)0x800FBC20,*(f32*)(p+0x94),*(f32*)(p+0x98));
    ((void (*)(void*))0x80010108)(p+0x74);
    f32 zero=*(volatile f32*)0x800F13AC;((void (*)(f32,f32,f32,f32))0x800B41FC)(zero,zero,zero,zero);
}
extern "C" void *func_8001150C(void *self){
    u8 *p=(u8*)self;((void (*)(void*))0x800105A0)(self);*(u32*)(p+0x70)=0x80190930;
    for(u32 i=0;i<6;i++)((void (*)(void*))0x8001009C)(p+0x74+i*0x2C);
    ((void (*)(void*))0x80010784)(p+0x17C);((void (*)(void*))0x80010784)(p+0x208);
    for(u32 i=0;i<6;i++){
        u8 *sprite=p+0x74+i*0x2C,*game=(u8*)*(volatile u32*)0x801A5B44;
        ((void (*)(void*,u32))0x800101B8)(sprite,*(u32*)(game+0x518)+0x468);
        ((void (*)(void*,u32))0x800100CC)(sprite,0x800F13B0);
        f32 scale=*(volatile f32*)0x800F13B8;((void (*)(void*,f32,f32))0x8001034C)(sprite,scale,scale);
    }
    ((void (*)(void*,u32))0x8001083C)(p+0x208,0x43);((void (*)(void*,u32))0x8001084C)(p+0x208,1);
    ((void (*)(void*,f32))0x80010E74)(p+0x208,*(volatile f32*)0x800F13BC);
    *(u32*)(p+0x294)=226;*(u32*)(p+0x298)=219;*(u32*)(p+0x2A4)=241;*(u32*)(p+0x2A8)=109;
    *(u32*)(p+0x2AC)=36;*(u32*)(p+0x2B0)=127;*(u32*)(p+0x2B8)=0;*(u32*)(p+0x29C)=0;*(u32*)(p+0x2A0)=127;return self;
}

extern "C" void *func_8001009C(void *self){
    u8 *p=(u8*)self;f32 zero=*(volatile f32*)0x800F12CC,one=*(volatile f32*)0x800F12D0;
    *(f32*)(p+0x24)=zero;*(f32*)(p+0x1C)=one;*(u32*)(p+0x28)=0;
    *(f32*)(p+0x20)=zero;*(f32*)(p+0x18)=one;return self;
}
extern "C" void setCurrentShader__9C2DSpritePc(void *self,u8 *name){
    u32 *p=(u32*)self;p[1]=((u32 (*)(u32,u8*))0x800B6C24)(p[0],name);
    ((void (*)(void*))0x80010254)(self);
}
extern "C" void func_80010108(void *self){
    u8 *p=(u8*)self;u32 gds=*(u32*)p,shader=*(u32*)(p+4);
    f32 left=*(f32*)(p+0x20)-((f32 (*)(void*))0x800101C0)(self);
    f32 top=*(f32*)(p+0x24)-((f32 (*)(void*))0x800101C8)(self);
    f32 x=*(f32*)(p+0x20)+*(f32*)(p+8);x=x-((f32 (*)(void*))0x800101C0)(self);
    f32 height=((f32 (*)(void*))0x800101C8)(self);
    f32 bottom=*(f32*)(p+0x24)+*(f32*)(p+0xC);bottom=bottom-height;
    ((void (*)(u32,u32,u32,f32,f32,f32,f32))0x800B44EC)(gds,shader,*(u32*)(p+0x28),left,top,x,bottom);
}
extern "C" f32 func_800101D0(void *self,f32 scale){
    u32 *p=(u32*)self;u32 width=((u32 (*)(u32,u32))0x800B42A4)(p[1],p[0]);
    u32 total=((u32 (*)(u32))0x800B6A90)(width);
    f32 scaled=(f32)width*scale;return scaled/(f32)total;
}
extern "C" void func_80010254(void *self){
    u8 *p=(u8*)self;u32 width=((u32 (*)(u32,u32))0x800B42A4)(*(u32*)(p+4),*(u32*)p);
    u32 total=((u32 (*)(u32))0x800B6A90)(width);
    f32 size=(f32)width* *(f32*)(p+0x18);size=size/(f32)total;*(f32*)(p+8)=size;
    u32 height=((u32 (*)(u32,u32))0x800B425C)(*(u32*)(p+4),*(u32*)p);
    total=((u32 (*)(u32))0x800B6A98)(height);
    f32 half=*(volatile f32*)0x800F12E8;
    *(f32*)(p+0x10)=*(f32*)(p+8)*half;
    size=(f32)height* *(f32*)(p+0x1C);size=size/(f32)total;
    *(f32*)(p+0xC)=size;*(f32*)(p+0x14)=size*half;
}
extern "C" void func_8001034C(void *self,f32 x,f32 y){
    *(f32*)((u8*)self+0x18)=x;*(f32*)((u8*)self+0x1C)=y;((void (*)(void*))0x80010254)(self);
}
static void frontend_copy_pair(u8 *destination,const u8 *source){
    u32 first=*(const u32*)source,second=*(const u32*)(source+4);
    *(u32*)destination=first;*(u32*)(destination+4)=second;
}
extern "C" void func_800103D4(void *self,void *first,void *second){
    u8 *p=(u8*)self;frontend_copy_pair(p+0x2C,(u8*)first);frontend_copy_pair(p+0x34,(u8*)second);
    frontend_copy_pair(p+0x10,(u8*)first);frontend_copy_pair(p+0x18,(u8*)second);
}
extern "C" void func_80010418(void *self){
    u8 *p=(u8*)self;f32 time=*(f32*)(p+0x20),a=*(f32*)(p+0x10),b=*(f32*)(p+0x14),c=*(f32*)(p+0x18),d=*(f32*)(p+0x1C);
    *(u32*)(p+0x28)=0;*(f32*)(p+0x38)=d;*(f32*)(p+0x24)=time;
    *(f32*)(p+0x2C)=a;*(f32*)(p+0x30)=b;*(f32*)(p+0x34)=c;
}
extern "C" void func_8001044C(void *self,void *a,void *b,void *c,void *d,f32 duration){
    u8 *p=(u8*)self;*(u32*)(p+0x28)=1;((void (*)(void*,void*,void*))0x800103D4)(self,a,b);
    frontend_copy_pair(p,(u8*)a);frontend_copy_pair(p+8,(u8*)b);frontend_copy_pair(p+0x10,(u8*)c);
    frontend_copy_pair(p+0x18,(u8*)d);*(f32*)(p+0x24)=*(volatile f32*)0x800F12FC;*(f32*)(p+0x20)=duration;
}
static f32 frontend_fmadds(f32 x,f32 scale,f32 offset);
extern "C" void func_800104EC(void *self){
    u8 *p=(u8*)self;if(!*(u32*)(p+0x28))return;
    f32 time=*(f32*)(p+0x24)+*(volatile f32*)0x800F1300;*(f32*)(p+0x24)=time;
    f32 duration=*(f32*)(p+0x20);
    if(time>=duration){
        u32 a=*(u32*)(p+0x10),b=*(u32*)(p+0x14),c=*(u32*)(p+0x18),d=*(u32*)(p+0x1C);
        *(u32*)(p+0x28)=0;*(u32*)(p+0x34)=c;*(u32*)(p+0x38)=d;*(u32*)(p+0x2C)=a;*(u32*)(p+0x30)=b;return;
    }
    f32 ratio=time/duration;
    for(u32 i=0;i<4;i++){
        f32 start=*(f32*)(p+i*4),end=*(f32*)(p+0x10+i*4),difference=end-start;
        *(f32*)(p+0x2C+i*4)=frontend_fmadds(difference,ratio,start);
    }
}
extern "C" void *__11FE_CControl(void *self){
    u8 *p=(u8*)self;*(u32*)(p+0x70)=0x80190A80;((void (*)(void*))0x800103C8)(self);
    f32 zero=*(volatile f32*)0x800F1304;
    *(u32*)(p+0x50)=0;*(u32*)(p+0x48)=1;*(f32*)(p+0x3C)=zero;*(u32*)(p+0x60)=128;
    *(u32*)(p+0x44)=1;*(u32*)(p+0x4C)=0;*(f32*)(p+0x40)=zero;
    *(u32*)(p+0x6C)=0;*(u32*)(p+0x68)=0;*(u32*)(p+0x64)=128;*(u32*)(p+0x58)=128;*(u32*)(p+0x5C)=128;return self;
}
extern "C" void func_80010620(void *self,u32 flags){
    *(u32*)((u8*)self+0x70)=0x80190A80;if(flags&1)((void (*)(void*))0x800C6FC8)(self);
}
extern "C" void *__10FE_CBitmap(void *self){
    u8 *p=(u8*)self;((void (*)(void*))0x800105A0)(self);*(u32*)(p+0x70)=0x80190A50;
    ((void (*)(void*))0x8001009C)(p+0x74);*(u32*)(p+0x9C)=(u32)(p+0x58);return self;
}
extern "C" void func_800106D0(void *self,u32 flags){
    *(u32*)((u8*)self+0x70)=0x80190A50;((void (*)(void*,u32))0x80010620)(self,flags);
}

extern "C" void frontend_bouncing_body(void *self,u32 *color) {
    u8 *p=(u8*)self;
    if(!*(u32*)(p+0x7EC))return;
    u32 slot=p[0x7F0],offset=slot*0x34;u8 *entry=p+offset;
    u8 *game=(u8*)*(volatile u32*)0x801A5B44;
    if((*(u32*)(game+0x500)&0x00FFFF00)==0){
        if(*(u32*)(entry+0x7F4)&&entry[0x7FC]==110){entry[0x7FC]=109;*(u32*)(entry+0x7F8)=1;}
        entry[0x7FC]=(u8)(entry[0x7FC]+1);
        if(entry[0x7FC]==130){
            p[0x7F0]=(u8)(((u8)(p[0x7F0]+1))%6);
            if(p[0x7F0]==p[0x7F1])*(u32*)(p+0x7EC)=0;
            return;
        }
        if(!*(u32*)(entry+0x7F8)){
            f32 *position=(f32*)(entry+0x808),*velocity=(f32*)(entry+0x810),*angle=(f32*)(entry+0x818);
            for(u32 i=0;i<2;i++){position[i]=position[i]+velocity[i];velocity[i]=velocity[i]+*(volatile f32*)0x800F5530;}
            if(position[0]>*(f32*)(entry+0x820)){
                position[0]=*(f32*)(entry+0x820);velocity[0]=velocity[0]* *(volatile f32*)0x800F5534;
                angle[0]=angle[0]* *(volatile f32*)0x800F5538;
                if(angle[0]==*(volatile f32*)0x800F553C)angle[0]=*(volatile f32*)0x800F5540;
            }
            f32 gap=*(f32*)(entry+0x824)* *(volatile f32*)0x800F5544;
            f32 ceiling=position[0]-gap;
            if(position[1]>ceiling){
                position[1]=ceiling;velocity[1]=velocity[1]* *(volatile f32*)0x800F5534;
                if(velocity[0]<velocity[1])velocity[1]=velocity[0];
                angle[1]=angle[1]* *(volatile f32*)0x800F5538;
                if(angle[1]==*(volatile f32*)0x800F553C)angle[1]=*(volatile f32*)0x800F5548;
            }
        }
    }
    for(u32 i=0;i<4;i++)color[i]=*(volatile u32*)(0x800F5520+i*4);
    if(entry[0x7FC]>110)color[3]=(130-(u32)entry[0x7FC])*5;
    *(f32*)(p+0x14)=*(f32*)(entry+0x824);*(u32*)(p+0x18)=(u32)color;
    for(u32 i=0;i<2;i++){
        f32 angle=*(f32*)(entry+0x818+i*4)/ *(volatile f32*)0x800F554C;
        angle=angle* *(volatile f32*)0x800F5550;
        f32 sine=((f32 (*)(f32))0x800814EC)(angle);
        angle=*(f32*)(entry+0x818+i*4)/ *(volatile f32*)0x800F554C;
        angle=angle* *(volatile f32*)0x800F5550;
        f32 cosine=((f32 (*)(f32))0x800813EC)(angle);
        ((void (*)(f32,f32,f32,f32))0x800B41FC)(sine,cosine,*(volatile f32*)0x800F5554,*(f32*)(entry+0x808+i*4));
        u32 text=*(u32*)(entry+0x800+i*4);
        if(text)((void (*)(void*,u32,...))0x8000B91C)(p+0x10,text,(f64)*(volatile f32*)0x800F5554,(f64)*(f32*)(entry+0x808+i*4));
    }
    f32 zero=*(volatile f32*)0x800F553C;
    ((void (*)(f32,f32,f32,f32))0x800B41FC)(zero,zero,zero,zero);
}
extern "C" __attribute__((naked)) void ProcessBouncingText__4COSD(void *self) {
    asm volatile("stwu 1,-80(1)\n\tmflr 0\n\tstw 0,84(1)\n\taddi 4,1,8\n\tbl frontend_bouncing_body\n\tlwz 0,84(1)\n\tmtlr 0\n\taddi 1,1,80\n\tblr");
}

// The original template includes two untouched stack words. Receive the actual
// caller-relative storage through the ABI bridge, preserving their raw bits.
extern "C" void *frontend_bank_constructor_body(void *self,u32 *value) {
    u32 *header=((u32 *(*)(u32))0x800C6F38)(0x14);
    header[0]=0;header[1]=0;header[3]=0;
    u32 *instances=((u32 *(*)(u32))0x800C6F38)(0x2600);
    u32 zero=*(volatile u32*)0x800F6C30;
    u32 one=*(volatile u32*)0x800F6C34;
    for(u32 i=0;i<8;i++)value[i]=zero;
    value[3]=one;value[8]=zero;
    value[9]=*(volatile u32*)0x800F6C38;
    value[10]=one;value[11]=one;
    *(u16*)((u8*)value+0x30)=0x96;
    *(u16*)((u8*)value+0x32)=0x2EE;
    value[13]=4;value[15]=0xFFFFFFFF;value[17]=0;value[18]=0;
    header[3]=(u32)instances+0x2600;header[0]=(u32)instances;header[1]=(u32)instances;
    for(u32 slot=0;slot<128;slot++) {
        u32 *destination=instances+slot*19;
        if(destination)for(u32 word=0;word<19;word++)destination[word]=value[word];
    }
    *(u32*)self=(u32)header;
    value[18]=0;header[1]=(u32)instances+0x2600;header[4]=1;value[17]=0;
    *((u32*)self+1)=((u32 (*)(void*))0x8007C940)(self);
    ((void (*)(void*))0x8007C9BC)(self);
    return self;
}
extern "C" __attribute__((naked)) void *func_8007C404(void *self) {
    asm volatile("stwu 1,-112(1)\n\tmflr 0\n\tstw 0,116(1)\n\taddi 4,1,16\n\tbl frontend_bank_constructor_body\n\tlwz 0,116(1)\n\tmtlr 0\n\taddi 1,1,112\n\tblr");
}

// Batch 04: original bank loading and frontend/OSD state flow.
extern "C" void func_8007B0A4(void *self,u32 level,u32 count,u8 *characters) {
    u8 *p=(u8*)self;u8 level_binary[64],level_header[64],binaries[4][64],headers[4][64];
    u8 *paths[14]={(u8*)0x801836EC,(u8*)0x801836CC,(u8*)0x8018372C,(u8*)0x8018370C};
    p[0x1D]=1;p[0x1E]=2;p[0x21]=3;
    ((void (*)(void*,u32))0x80082AD4)(level_binary,0x8018365C);
    u8 *level_name=(u8*)(0x801833B0+level*10);
    ((void (*)(void*,void*))0x8008299C)(level_binary,level_name);
    ((void (*)(void*,u32))0x8008299C)(level_binary,0x800F6BC8);
    ((void (*)(void*,u32))0x80082AD4)(level_header,0x80183678);
    ((void (*)(void*,void*))0x8008299C)(level_header,level_name);
    ((void (*)(void*,u32))0x8008299C)(level_header,0x800F6BD0);
    paths[4]=level_header;paths[5]=level_binary;
    u8 key=p[0x21];p[0x21]=(u8)(key+1);p[0x20]=0;p[0x1F]=key;
    u8 path_slot=6;
    for(u8 i=0;i<count;i=(u8)(i+1)){
        u8 character=characters[i];bool present=false;
        for(u8 j=0;j<p[0x20];j=(u8)(j+1)){if(p[0x18+j]==character){present=true;break;}}
        if(!present){
            u8 slot=p[0x20];u8 *name=(u8*)(0x8017D47E + character*0xD8);
            ((void (*)(void*,u32))0x80082AD4)(binaries[slot],0x80183694);
            ((void (*)(void*,void*))0x8008299C)(binaries[slot],name);
            ((void (*)(void*,u32))0x8008299C)(binaries[slot],0x800F6BC8);
            ((void (*)(void*,u32))0x80082AD4)(headers[slot],0x801836B0);
            ((void (*)(void*,void*))0x8008299C)(headers[slot],name);
            ((void (*)(void*,u32))0x8008299C)(headers[slot],0x800F6BD0);
            p[0x18+slot]=character;
            paths[path_slot]=headers[slot];path_slot=(u8)(path_slot+1);
            paths[path_slot]=binaries[slot];path_slot=(u8)(path_slot+1);
            p[0x20]=(u8)(p[0x20]+1);
        }
    }
    for(u8 i=1;i<(u32)p[0x21]+p[0x20];i=(u8)(i+1)){
        ((void (*)(void*,void*,u32))0x8007BD64)(paths[(i-1)*2],paths[(i-1)*2+1],i);
    }
    *(u32*)(p+0x10)=1;
}

static void frontend_music_play(u8 *self,u32 offset,u32 sound) {
    u32 temporary[2];((void (*)(void*,void*,u32))0x8007B7F4)(temporary,self,sound);
    ((void (*)(void*,void*))0x8007C274)(self+offset,temporary);
    ((void (*)(void*))0x8007C2F0)(temporary);
}

extern "C" void func_8007B378(void *self) {
    u8 *p=(u8*)self;
    if(p[0x22]!=0){p[0x22]=(u8)(p[0x22]-1);}
    else{
        u8 *game=*(u8 *volatile*)0x801A5B44;
        if(*(u32*)(game+0x2D8AC)==0){
            u32 mode=(*(u8**)(game+0x518))[0x5BD];
            if(mode==3 || mode==6 || mode==8){
                u16 elapsed=(u16)(*(u16*)(p+0x24)+1);*(u16*)(p+0x24)=elapsed;
                u32 fps=*(volatile u32*)0x800FC960;
                u32 interval=mode==8?fps/12:fps>>2;
                if(elapsed==interval){
                    u32 temporary[2];((void (*)(void*,u32,u32))0x8007B7F4)(temporary,*(u32*)(game+0x2D894),0);
                    ((void (*)(void*))0x8007C2F0)(temporary);*(u16*)(p+0x24)=0;
                }
            }else if(mode==0 || mode==7){
                u32 sound=mode==0?1:0;
                if(*(u32*)(p+0x28)==0){*(u32*)(p+0x28)=1;frontend_music_play(p,0x68,sound);}
                else if(((s32 (*)(void*,void*))0x8007B9B0)(self,p+0x68)==0){frontend_music_play(p,0x68,sound);}
            }else if(mode==11 || mode==12){
                u32 first=mode==11?0:2,second=mode==11?1:4;
                if(*(u32*)(p+0x28)==0){
                    *(u32*)(p+0x28)=1;frontend_music_play(p,0x68,first);frontend_music_play(p,0x70,second);
                }else if(((s32 (*)(void*,void*))0x8007B9B0)(self,p+0x68)==0){frontend_music_play(p,0x68,first);}
                else if(((s32 (*)(void*,void*))0x8007B9B0)(self,p+0x70)==0){frontend_music_play(p,0x70,second);}
            }
        }
        p[0x22]=4;((void (*)(f32))0x800BFA78)(*(f32*)p);
        ((void (*)(f32))0x800BF40C)(*(f32*)(p+4));
    }
    ((void (*)(f32))0x8007BCE4)(*(volatile f32*)0x800F6BD8);
    u8 *game=*(u8 *volatile*)0x801A5B44,*camera=*(u8**)(game+0x2D878);
    f32 position[3]={*(f32*)(camera+0x2F8),*(f32*)(camera+0x2FC),*(f32*)(camera+0x300)};
    f32 direction[3]={*(f32*)(camera+0x2EC)-position[0],*(f32*)(camera+0x2F0)-position[1],*(f32*)(camera+0x2F4)-position[2]};
    ((void (*)(void*))0x800037F8)(direction);
    ((void (*)(f32,f32,f32))0x8007CFF8)(position[0],position[1],-position[2]);
    ((void (*)(f32,f32,f32))0x8007D088)(direction[0],direction[1],-direction[2]);
}

static f32 frontend_constant(u32 address) {return *(volatile f32*)address;}
static void frontend_voice_vector(u32 service,u8 *instance,u32 offset,bool position) {
    f32 value[3]={*(f32*)(instance+offset),*(f32*)(instance+offset+4),*(f32*)(instance+offset+8)};
    if(position){((void (*)(u32,u32,void*))service)(*(u32*)(instance+0x38),0,value);}
    else{((void (*)(u32,void*))service)(*(u32*)(instance+0x38),value);}
}

extern "C" {
s32 func_8007CA70(void *self);
s32 func_8007CB14(void *instance);

// 0x8007C138, 44 bytes: initialize the global event-bank registry.
void func_8007C138() {
    ((void (*)(u32,u32))0x8007C060)(1,0xFFFF);
}
// 0x8007C164, 44 bytes: dispose of the global event-bank registry.
void func_8007C164() {
    ((void (*)(u32,u32))0x8007C060)(0,0xFFFF);
}
// 0x8007C314, 56 bytes: request stop, then release the caller's handle.
void func_8007C314(void *handle) {
    u8 *p=*(u8**)handle;
    if(p!=0){
        *(u32*)(p+0x34)|=0x20000;
        ((void (*)(void*))0x8007C2F0)(handle);
    }
}
// 0x8007C34C, 84 bytes.
s32 AUD_EventInstanceActive(void *handle) {
    u8 *p=*(u8**)handle;
    s32 active=0;
    if(p!=0){
        s32 exists=0;
        if(*(u32*)(p+0x44)!=0 || *(u32*)(p+0x48)!=0){exists=1;}
        if(exists!=0 && *(u32*)(*(u8**)handle+0x48)!=0){active=1;}
    }
    return active;
}
// 0x8007C914, 44 bytes: initialize default event playback parameters.
void func_8007C914() {
    ((void (*)(u32,u32))0x8007C890)(1,0xFFFF);
}
// 0x8007C940, 52 bytes: allocate an empty two-word handle.
void *func_8007C940() {
    u32 *p=(u32*)((void *(*)(u32))0x800C6F38)(8);
    p[1]=0;p[0]=0;
    return p;
}
// 0x8007C974, 72 bytes: destroy the owned event record, then free it.
void func_8007C974(void *self) {
    u8 *p=(u8*)self;
    if(*(u32*)(p+4)!=0){
        func_8007CA70(self);
        ((void (*)(void*))0x800C6FC8)(*(void**)(p+4));
        *(u32*)(p+4)=0;
    }
}
// 0x8007CA70, 92 bytes.
s32 func_8007CA70(void *self) {
    u8 *p=(u8*)self;
    if(*(u32*)(p+4)!=0){
        u32 value=**(u32**)(p+4);
        if(value!=0){
            ((void (*)(u32,u32))0x800BD3C0)(value,0x8000F504);
            **(u32**)(p+4)=0;
        }
    }
    return 1;
}
// 0x8007CACC, 72 bytes: global pause flag and matching driver route.
void func_8007CACC(s32 pause) {
    *(volatile u32*)0x801839D0=(u32)pause;
    if(pause!=0){((void (*)(u32,u32))0x800BE310)(0xFFFFFFFF,0);}
    else{((void (*)(u32,u32))0x800BE3B8)(0xFFFFFFFF,0);}
}
// 0x8007CB14, 52 bytes: normalize the driver's playing-status result.
s32 func_8007CB14(void *instance) {
    s32 result=((s32 (*)(u32))0x800BE468)(*(u32*)((u8*)instance+0x38));
    return result!=0?1:0;
}
}

extern "C" {
// Batch 02. Registry lifecycle. The second argument is the original selector.
// 0x8007C060, 216 bytes.
void func_8007C060(s32 initialize,u32 selector) {
    if(selector!=0xFFFF){return;}
    volatile u32 *registry=(volatile u32*)0x801AB9B0;
    if(initialize!=0){
        registry[1]=0;
        u32 *head=(u32*)((void *(*)(u32))0x800AD198)(0x18);
        registry[1]=(u32)head;registry[2]=0;*(volatile u8*)0x801AB9BC=0;
        head[0]=0;((u32*)registry[1])[1]=0;
        head=(u32*)registry[1];head[2]=(u32)head;
        head=(u32*)registry[1];head[3]=(u32)head;
    }else{
        if(registry[2]!=0){
            ((void (*)(u32,u32))0x800E4ECC)(0x801AB9B0,((u32*)registry[1])[1]);
            u32 *head=(u32*)registry[1];head[2]=(u32)head;
            ((u32*)registry[1])[1]=0;
            head=(u32*)registry[1];head[3]=(u32)head;registry[2]=0;
        }
        if(registry[1]!=0){((void (*)(u32,u32))0x800ACF24)(registry[1],0x18);}
    }
}
// 0x8007C190, 188 bytes: completion/retrigger flags and timed stop.
void func_8007C190(void *instance,f32 delta) {
    u8 *p=(u8*)instance;
    if(*(u32*)(p+0x48)==0){return;}
    u32 flags=*(u32*)(p+0x34),playing=(flags>>18)&1;
    *(u32*)(p+0x48)=playing;
    if((flags&2)!=0 && *(u32*)(p+0x44)!=0){
        if(playing==0){*(u32*)(p+0x48)=1;*(u32*)(p+0x34)=flags|0x10000;}
        return;
    }
    flags=*(u32*)(p+0x34);
    if((flags&0x20)==0){return;}
    f32 remaining=*(f32*)(p+0x24)-delta,zero=*(volatile f32*)0x800F6C14;
    *(f32*)(p+0x24)=remaining;
    if(remaining<=zero){
        *(f32*)(p+0x24)=zero;
        if(*(u32*)(p+0x48)!=0){*(u32*)(p+0x34)=flags|0x20000;}
        *(u32*)(p+0x48)=0;
    }else if(*(u32*)(p+0x48)==0 && (flags&1)!=0){
        *(u32*)(p+0x48)=1;*(u32*)(p+0x34)=flags|0x10000;
    }
}
// 0x8007C3A0, 100 bytes: find an instance with no references and no live voice.
s32 func_8007C3A0(void *range,u32 *index) {
    u8 *p=*(u8**)range,*end=*(u8**)((u8*)range+4);
    *index=0;
    while(p!=end){
        if(*(u32*)(p+0x44)==0 && *(u32*)(p+0x48)==0){return 1;}
        p+=0x4C;++*index;
    }
    return 0;
}
// 0x8007C584, 256 bytes: release bank ownership, instance storage and driver record.
void func_8007C584(void *self,u32 deleting) {
    u32 *handle=(u32*)self;u8 *range=(u8*)handle[0];
    if(range!=0){
        u32 refs=*(u32*)(range+0x10)-1;*(u32*)(range+0x10)=refs;
        if(refs==0){
            range=(u8*)handle[0];
            if(range!=0){
                u8 *p=*(u8**)range,*end=*(u8**)(range+4);
                while(p!=end){*(u32*)(p+0x44)=0;*(u32*)(p+0x48)=0;p+=0x4C;}
                p=*(u8**)range;
                if(p!=0){
                    u32 difference=*(u32*)(range+0xC)-(u32)p;
                    u32 bytes=(u32)((s32)(difference*0x286BCA1Bu)>>2)*0x4C;
                    if(bytes>0x80){((void (*)(void*))0x800C6FC8)(p);}
                    else{((void (*)(void*,u32))0x800ACF24)(p,bytes);}
                }
                ((void (*)(void*))0x800C6FC8)(range);
            }
            handle[0]=0;
        }
    }
    if(handle[1]!=0 && ((s32 (*)(void*))0x8007C9D0)(self)==0){func_8007C974(self);}
    if((deleting&1)!=0){((void (*)(void*))0x800C6FC8)(self);}
}
// 0x8007C71C, 196 bytes: copy 56-byte defaults into the chosen 76-byte instance.
void *func_8007C71C(void *out,void *bank,u32 index,void *description,void *defaults) {
    u8 *instance=**(u8***)bank+index*0x4C;
    u32 *target=(u32*)instance,*source=(u32*)defaults;
    for(u32 i=0;i<14;++i){target[i]=source[i];}
    u32 refs=*(u32*)(instance+0x44);
    *(u32*)(instance+0x3C)=((u32*)description)[0];
    *(u32*)(instance+0x40)=((u32*)description)[1];
    *(u32*)(instance+0x44)=refs+1;
    ((void (*)(void*,void*))0x8007CD60)(bank,instance);
    ((u32*)out)[0]=(u32)instance;((u32*)out)[1]=0;return out;
}
// 0x8007C890, 132 bytes: initialize default spatial/volume/pitch/timing values.
void func_8007C890(s32 initialize,u32 selector) {
    if(selector!=0xFFFF || initialize==0){return;}
    volatile u8 *p=(volatile u8*)0x801AB9C0;
    f32 zero=*(volatile f32*)0x800F6C3C,one=*(volatile f32*)0x800F6C40;
    f32 duration=*(volatile f32*)0x800F6C44;
    *(volatile f32*)p=zero;*(volatile u32*)(p+0x34)=4;
    *(volatile f32*)(p+0x20)=zero;*(volatile f32*)(p+0x24)=duration;
    *(volatile f32*)(p+0x2C)=one;
    *(volatile u16*)(p+0x30)=150;*(volatile u16*)(p+0x32)=750;
    *(volatile f32*)(p+4)=zero;*(volatile f32*)(p+8)=zero;
    *(volatile f32*)(p+0xC)=one;
    *(volatile f32*)(p+0x10)=zero;*(volatile f32*)(p+0x14)=zero;
    *(volatile f32*)(p+0x18)=zero;*(volatile f32*)(p+0x1C)=zero;
    *(volatile f32*)(p+0x28)=one;
}
// 0x8007C274, 124 bytes: assign a handle, maintaining the instance reference count.
void *func_8007C274(void *self,void *other) {
    u32 *a=(u32*)self,*b=(u32*)other;
    if(a[1]!=b[1] || a[0]!=b[0]){
        ((void (*)(void*))0x8007C2F0)(self);
        a[1]=b[1];a[0]=b[0];
        if(a[0]!=0){u32 *refs=(u32*)(a[0]+0x44);++*refs;}
    }
    return self;
}
// 0x8007C9E4, 140 bytes: open PSH/PSK filenames with six original driver callbacks.
s32 func_8007C9E4(void *self,u32 header_path,u32 binary_path) {
    u32 record=((u32 (*)(u32,u32,u32,u32,u32,u32,u32,u32))0x800BCFBC)(
        header_path,binary_path,0x8000C534,0x8000C620,0x8000C684,0x8000C648,0x8000C498,0x8000F4C8);
    **(u32**)((u8*)self+4)=record;
    ((void (*)(u32))0x800BF39C)(1);
    return **(u32**)((u8*)self+4)!=0?1:0;
}
// 0x8007CFF8, 144 bytes: listener position; reload globals after the external clear.
void func_8007CFF8(f32 x,f32 y,f32 z) {
    *(volatile f32*)0x801839A8=x;*(volatile f32*)0x801839AC=y;*(volatile f32*)0x801839B0=z;
    f32 scratch[3];((void (*)(void*,u32,u32))0x80082874)(scratch,0,12);
    scratch[0]=*(volatile f32*)0x801839A8;scratch[1]=*(volatile f32*)0x801839AC;scratch[2]=*(volatile f32*)0x801839B0;
    f32 value[3]={scratch[0],scratch[1],scratch[2]};
    ((void (*)(void*))0x800BF19C)(value);
}
// 0x8007D088, 152 bytes: listener velocity, with the same original reload behavior.
void func_8007D088(f32 x,f32 y,f32 z) {
    *(volatile f32*)0x801839C0=x;*(volatile f32*)0x801839C4=y;*(volatile f32*)0x801839C8=z;
    f32 scratch[3];((void (*)(void*,u32,u32))0x80082874)(scratch,0,12);
    scratch[0]=*(volatile f32*)0x801839C0;scratch[1]=*(volatile f32*)0x801839C4;scratch[2]=*(volatile f32*)0x801839C8;
    f32 value[3]={scratch[0],scratch[1],scratch[2]};
    ((void (*)(void*))0x800BF1BC)(value);
}
// 0x8007BD64, 268 bytes: insert an event bank only when its key is absent.
s32 func_8007BD64(u32 header_path,u32 binary_path,u32 key) {
    u8 *head=*(u8 *volatile*)0x801AB9B4,*best=head;
    u8 *node=*(u8**)(head+4);
    while(node!=0){
        if(*(u32*)(node+0x10)>=key){best=node;node=*(u8**)(node+8);}
        else{node=*(u8**)(node+0xC);}
    }
    head=*(u8 *volatile*)0x801AB9B4;
    if(best==head || key<*(u32*)(best+0x10)){best=head;}
    if(best!=head){return 0;}
    void *bank=((void *(*)(u32))0x800C6F38)(8);
    bank=((void *(*)(void*))0x8007C404)(bank);
    if(((s32 (*)(void*,u32,u32))0x8007C9E4)(bank,header_path,binary_path)!=0){
        u32 pair[2]={key,(u32)bank},iterator[2];
        ((void (*)(void*,u32,void*))0x800E4DB4)(iterator,0x801AB9B0,pair);
        return 1;
    }
    if(bank!=0){((void (*)(void*,u32))0x8007C584)(bank,3);}
    return 0;
}
// 0x80015944, 72 bytes: select a loaded background or the null background.
void setBackground__9CFrontEnd11BACKGROUNDS(void *self,u32 background) {
    u8 *entry=(u8*)self+background*0x34;
    ((void (*)(void*))0x800B5598)(*(u32*)(entry+0x68)!=0?entry+0x6C:0);
}
// 0x8001599C, 104 bytes: release the 22 frontend objects through adjusted vtables.
void Shutdown__9CFrontEnd(void *self) {
    u8 **slots=(u8**)((u8*)self+4);
    for(u32 i=0;i<22;++i){
        u8 *object=slots[i];
        if(object!=0){
            u8 *vtable=*(u8**)(object+0x1C);
            ((void (*)(void*,u32))*(u32*)(vtable+0xC))(object+*(s16*)(vtable+8),3);
            slots[i]=0;
        }
    }
}
// 0x80015A04, 144 bytes: load a background, replacing its final extension by PS2.
s32 FE_Load__FPcUi(void *self,u32 background,u8 *name) {
    u8 path[256];
    u32 length=((u32 (*)(void*))0x80082B58)(name);
    ((void (*)(void*,void*))0x80082AD4)(path,name);
    path[length-3]='P';path[length-2]='S';path[length-1]='2';
    return ((s32 (*)(void*,void*))0x8000C440)((u8*)self+background*0x34+0x6C,path)!=0?1:0;
}
// 0x800156E4, 284 bytes: frontend resource groups and background availability flags.
void LoadData__9CFrontEndUc(void *self,u32 group) {
    u8 *p=(u8*)self;
    if(group==0){((void (*)(void*,u32))0x8000C440)(p+0x438,0x800F157C);}
    else if(group==1){((void (*)(void*,u32))0x8000C440)(p+0x468,0x800F1590);}
    else if(group==2){
        ((void (*)(void*,u32))0x8000C440)(p+0x4C8,0x800F15A0);
        ((void (*)(void*,u32))0x8000C314)(p+0x50C,0x800F15B4);
        ((void (*)(void*,u32))0x8000C440)(p+0x498,0x800F15C8);
        ((void (*)(void*,u32))0x8000C314)(p+0x4F8,0x800F15DC);
        *(u32*)(p+0x68)=0;
        *(u32*)(p+0x9C)=((u32 (*)(void*,u32,u32))0x80015A04)(self,1,0x800F15F0);
        *(u32*)(p+0xD0)=((u32 (*)(void*,u32,u32))0x80015A04)(self,2,0x800F1600);
        *(u32*)(p+0x104)=((u32 (*)(void*,u32,u32))0x80015A04)(self,3,0x800F1614);
        *(u32*)(p+0x138)=((u32 (*)(void*,u32,u32))0x80015A04)(self,4,0x800F1624);
    }
}
// 0x80015800, 324 bytes: language and red/blue variant choose the loading artwork.
void LoadLoadingScreenData__9CFrontEnd(void *self) {
    u8 *p=(u8*)self,path[256];
    *(u32*)(p+0x138)=0;*(u32*)(p+0x68)=0;*(u32*)(p+0x9C)=0;
    *(u32*)(p+0xD0)=0;*(u32*)(p+0x104)=0;
    for(u32 i=0;i<13;++i){path[i]=*(volatile u8*)(0x800F1638+i);}
    s32 language=((s32 (*)())0x8001006C)();u32 suffix=0x800F1658;
    if(language==1){suffix=0x800F1648;}else if(language==3){suffix=0x800F164C;}
    else if(language==4){suffix=0x800F1650;}else if(language==5){suffix=0x800F1654;}
    ((void (*)(void*,u32))0x8008299C)(path,suffix);
    ((void (*)(void*,u32))0x8008299C)(path,*(volatile u32*)0x801A5BFC!=0?0x800F165C:0x800F1664);
    *(u32*)(p+0x16C)=((u32 (*)(void*,u32,void*))0x80015A04)(self,5,path);
}
}

// Batch 03: menu dispatch, playback routing and HUD animation/render controls.
extern "C" {
void *func_80013F80(void *self) {
    u32 *p=(u32*)self;p[7]=0x80190B40;
    for(s32 i=3;i>=0;--i){p[i]=0;}
    p[6]=0;p[4]=0;p[5]=0;return self;
}
void func_8001432C(void *self,void *item,u32 slot) {
    u8 *p=(u8*)self,*chosen=(u8*)item;
    if(*(u32*)(chosen+0x48)==0){return;}
    if(*(u32*)(p+0x18)!=0){
        u8 *old=((u8**)p)[slot];if(old!=0){*(u32*)(old+0x4C)=0;}
        *(u32*)(chosen+0x4C)=1;((u8**)p)[slot]=chosen;
    }else{
        u8 *old=*(u8**)(p+0x10);
        while(old!=0){*(u32*)(old+0x4C)=0;old=*(u8**)(old+0x68);}
        *(u32*)(chosen+0x4C)=1;*(u8**)p=chosen;
    }
}
// Secondary entry in the original 0x8001432C assembly span.
void *func_800143A8(void *self,u32 slot) {return ((void**)self)[slot];}
void func_800143B4(void *self) {
    u8 *item=*(u8**)((u8*)self+0x10);
    while(item!=0){u8 *v=*(u8**)(item+0x70);
        ((void (*)(void*))*(u32*)(v+0x14))(item+*(s16*)(v+0x10));item=*(u8**)(item+0x68);}
}
s32 func_80014408(void *self) {
    u8 *item=*(u8**)((u8*)self+0x10);
    while(item!=0){u8 *v=*(u8**)(item+0x70);
        ((void (*)(void*))*(u32*)(v+0x1C))(item+*(s16*)(v+0x18));item=*(u8**)(item+0x68);}
    return 4;
}
void func_80014460(void *self) {
    u8 *item=*(u8**)((u8*)self+0x10);
    while(item!=0){u8 *v=*(u8**)(item+0x70);
        ((void (*)(void*))*(u32*)(v+0x24))(item+*(s16*)(v+0x20));item=*(u8**)(item+0x68);}
}
void *func_800144BC(void *self) {
    u8 *p=(u8*)self;*(u32*)(p+0x5DC)=1;p[0x5BC]=2;p[0x5BE]=6;p[0x5C0]=0;
    ((void (*)())0x80010078)();*(u32*)p=1;*(u32*)(p+0x5D4)=1;
    for(s32 i=22;i>=1;--i){((u32*)p)[i]=0;}
    *(u32*)(p+0x5D8)=1;((void (*)(void*))0x80015A94)(self);return self;
}
void func_80014F04(void *self) {
    u8 *p=(u8*)self;u32 background;
    if(*(u32*)p==16){background=*(volatile u32*)0x801A5BFC!=0?4:2;}
    else{background=*(volatile u32*)0x801A5BFC!=0?3:1;}
    u8 *game=*(u8 *volatile*)0x801A5B44;
    ((void (*)(void*,u32))0x80015944)(*(void**)(game+0x518),background);
    u8 *item=((u8**)(p+4))[*(u32*)p],*v=*(u8**)(item+0x1C);
    ((void (*)(void*))*(u32*)(v+0x24))(item+*(s16*)(v+0x20));
}
void func_800155BC(void *self) {
    u8 *p=(u8*)self;((void (*)(void*,u32))0x80015944)(self,5);
    u32 color[4];((void (*)(void*,u32,u32))0x80082874)(color,0,16);color[3]=127;
    f32 amount=frontend_constant(0x800F155C);
    if(p[0x433]!=0 && p[0x434]!=1){
        f32 numerator=(f32)((s32)p[0x433]-1),denominator=(f32)((s32)p[0x434]-1);
        f32 ratio=numerator/denominator;amount=amount-ratio;
    }
    if(amount<frontend_constant(0x800F1568)){amount=frontend_constant(0x800F1568);}
    if(amount>frontend_constant(0x800F155C)){amount=frontend_constant(0x800F155C);}
    f32 product=amount*frontend_constant(0x800F156C);
    f32 x=frontend_constant(0x800F1570)-product;
    ((void (*)(u32,u32,void*,f32,f32,f32,f32))0x800B44EC)(0,0,color,x,
        frontend_constant(0x800F1574),frontend_constant(0x800F1570),frontend_constant(0x800F1578));
}
void *func_8007BF28(void *out,void *description) {
    u32 handle[2]={0,0};u32 *desc=(u32*)description;
    if(desc[0]!=0xFFFFFFFF){
        u8 *head=*(u8 *volatile*)0x801AB9B4,*best=head,*node=*(u8**)(head+4);
        while(node!=0){if(*(u32*)(node+0x10)>=desc[1]){best=node;node=*(u8**)(node+8);}
            else{node=*(u8**)(node+0xC);}}
        head=*(u8 *volatile*)0x801AB9B4;
        if(best==head || desc[1]<*(u32*)(best+0x10)){best=head;}
        if(best!=*(u8 *volatile*)0x801AB9B4){
            u32 temporary[2];
            ((void (*)(void*,void*,void*,u32))0x8007C684)(temporary,*(void**)(best+0x14),description,0x801AB9C0);
            func_8007C274(handle,temporary);
            ((void (*)(void*))0x8007C2F0)(temporary);handle[1]=desc[1];
        }
    }
    ((void (*)(void*,void*))0x8007C24C)(out,handle);
    ((void (*)(void*))0x8007C2F0)(handle);return out;
}
void func_8007CBB0() {
    if(*(volatile u32*)0x801839D8!=0){
        for(u32 i=0;i<64;++i){((volatile u32*)0x801E3A00)[i]=0x12AE97BC;}
        *(volatile u32*)0x801839D8=0;
    }
    if(*(volatile u32*)0x801839DC==0){
        ((void (*)())0x800BCF9C)();
        ((void (*)(u32,u32,u32,u32))0x800BF1DC)(0,0x801ABA00,0x4000,0x258000);
        ((void (*)(u32))0x800C7270)(0);
    }
    ((void (*)(f32))0x800BF40C)(frontend_constant(0x800F6C60));
    ((void (*)(f32))0x800BF42C)(frontend_constant(0x800F6C60));
    f32 scratch[3];((void (*)(void*,u32,u32))0x80082874)(scratch,0,12);
    f32 position[3]={*(volatile f32*)0x801839A8,*(volatile f32*)0x801839AC,*(volatile f32*)0x801839B0};
    ((void (*)(void*))0x800BF19C)(position);
    f32 velocity[3]={*(volatile f32*)0x801839C0,*(volatile f32*)0x801839C4,*(volatile f32*)0x801839C8};
    ((void (*)(void*))0x800BF1BC)(velocity);
}
void func_8007CD60(void *self,void *instance) {
    u8 *p=(u8*)instance;
    u32 voice=((u32 (*)(u32,u32,u32,u32,u32))0x800BD4F0)(**(u32**)((u8*)self+4),*(u32*)(p+0x3C),1,0,0);
    f32 near_distance=(f32)*(u16*)(p+0x30),far_distance=(f32)*(u16*)(p+0x32);
    *(u32*)(p+0x38)=voice;
    ((void (*)(u32,f32,f32))0x800BEFE8)(voice,near_distance,far_distance);
    if((*(u32*)(p+0x34)&0x20)!=0){((void (*)(u32,f32))0x800BEF14)(*(u32*)(p+0x38),*(f32*)(p+0x28));}
    if((*(u32*)(p+0x34)&0x20)!=0){((void (*)(u32,f32))0x800BEE84)(*(u32*)(p+0x38),*(f32*)(p+0x2C));}
    if((*(u32*)(p+0x34)&4)!=0){frontend_voice_vector(0x800BF074,p,0,true);}
    if((*(u32*)(p+0x34)&8)!=0){frontend_voice_vector(0x800BF114,p,0x18,false);}
    *(u32*)(p+0x48)=1;*(u32*)(p+0x34)|=0x40000;
}
void func_8007CED8(void *self,void *instance) {
    u8 *p=(u8*)instance;u32 flags=*(u32*)(p+0x34);
    if((flags&0x10000)!=0){*(u32*)(p+0x34)=flags&~0x10000u;((void (*)(void*,void*))0x8007CD60)(self,instance);return;}
    if((flags&0x20000)!=0){*(u32*)(p+0x34)=flags&~0x20000u;((void (*)(void*,void*))0x8007CE98)(self,instance);return;}
    if((flags&0x80004)==0x80004){*(u32*)(p+0x34)=flags&~0x80000u;frontend_voice_vector(0x800BF074,p,0,true);}
    flags=*(u32*)(p+0x34);
    if((flags&0x100008)==0x100008){*(u32*)(p+0x34)=flags&~0x100000u;frontend_voice_vector(0x800BF114,p,0x18,false);}
    flags=*(u32*)(p+0x34);
    if((flags&0x800000)!=0){*(u32*)(p+0x34)=flags&~0x800000u;((void (*)(u32,f32))0x800BEE84)(*(u32*)(p+0x38),*(f32*)(p+0x2C));}
    flags=*(u32*)(p+0x34);
    // The original clears bit 0x20 here, rather than the pending bit 0x400000.
    if((flags&0x400000)!=0){*(u32*)(p+0x34)=flags&~0x20u;((void (*)(u32,f32))0x800BEF14)(*(u32*)(p+0x38),*(f32*)(p+0x28));}
}
}

extern "C" {
// 0x80060024, 768 bytes: full-meter notification and charge-bar oscillation.
void ProcessBerserkBar__4COSDUc(void *self,u32 player_index) {
    u8 *p=(u8*)self,*player=((u8**)(p+0x9EC))[player_index],*state=player+0x87BC;
    u8 *bar=p+player_index*0x14;
    if(*(u32*)(state+0x1C)!=0){
        *(f32*)(bar+0x664)=frontend_constant(0x800F5558);
        u8 frame=(u8)(bar[0x660]+1);bar[0x660]=frame>11?0:frame;return;
    }
    f32 charge=*(f32*)(state+0x18)/frontend_constant(0x800F555C);
    f32 full=frontend_constant(0x800F5560);
    if(charge==full && *(u32*)(bar+0x65C)==0){
        *(u32*)(bar+0x65C)=1;
        if(player[0xB3EC]==0){
            u8 *game=*(u8 *volatile*)0x801A5B44;
            if(*(u32*)(game+0x2D8D0)==0 && *(u32*)(game+0x2D8D4)==0){
                u32 first=((u32 (*)(u32))0x8000FFD4)(25),second=((u32 (*)(u32))0x8000FFD4)(26);
                ((void (*)(void*,u32,u32,u32,u32,f32,f32))0x8005FB44)(self,first,second,0,1,
                    frontend_constant(0x800F5564),frontend_constant(0x800F5568));
                game=*(u8 *volatile*)0x801A5B44;u32 temporary[2];
                ((void (*)(void*,u32,u32))0x8007B878)(temporary,*(u32*)(game+0x2D894),0);
                ((void (*)(void*,void*))0x8007C274)(p+0x770,temporary);
                ((void (*)(void*))0x8007C2F0)(temporary);
                *(u32*)(p+0x778)=*(volatile u32*)0x800FC960*5;
            }
        }
    }else if(charge!=full){*(u32*)(bar+0x65C)=0;}
    f32 minimum=frontend_constant(0x800F556C);
    if(charge<minimum){*(f32*)(bar+0x664)=frontend_constant(0x800F5558);return;}
    f32 step;
    if(charge<full){
        f32 amplitude=(charge-minimum)*frontend_constant(0x800F5570);
        amplitude=amplitude/frontend_constant(0x800F5574);*(f32*)(bar+0x668)=amplitude;
        f32 factor=charge*frontend_constant(0x800F5578);
        f32 divisor=frontend_constant(0x800F557C)-factor;step=amplitude/divisor;
    }else{*(f32*)(bar+0x668)=frontend_constant(0x800F5570);step=frontend_constant(0x800F5570);}
    f32 value=*(f32*)(bar+0x664),amplitude=*(f32*)(bar+0x668);
    if(*(u32*)(bar+0x66C)!=0){
        value=value+step;*(f32*)(bar+0x664)=value;
        if(value>amplitude){*(u32*)(bar+0x66C)=0;*(f32*)(bar+0x664)=*(f32*)(bar+0x668);}
    }else{
        value=value-step;*(f32*)(bar+0x664)=value;
        if(value< -amplitude){*(u32*)(bar+0x66C)=1;*(f32*)(bar+0x664)= -*(f32*)(bar+0x668);}
    }
}
// 0x80064F5C, 464 bytes: layered grab-timer countdown, including blinking marks.
void RenderGrabTimer__4COSDUc(void *self,u32 player_index) {
    u8 *p=(u8*)self,*player=((u8**)(p+0x9EC))[player_index];
    u32 layout_index=*(volatile u8*)0x801A5C9C;
    volatile f32 *rect=(volatile f32*)(0x80183020+layout_index*0xD8);
    u32 scratch[4];((void (*)(void*,u32,u32))0x80082874)(scratch,0,16);
    scratch[0]=127;scratch[1]=127;scratch[2]=127;scratch[3]=*(u32*)(p+0x994);
    u32 color[4]={scratch[0],scratch[1],scratch[2],scratch[3]};
    u16 *timer=(u16*)(player+0x87E4);
    if(*timer==0){return;}
    u8 *game=*(u8 *volatile*)0x801A5B44;
    ((void (*)(void*,u32,void*,f32,f32,f32,f32))0x800B44EC)(game+0x210,*(u32*)(p+0x6AC),color,rect[0],rect[2],rect[1],rect[3]);
    u16 tick=(u16)(*(volatile u32*)0x800FC960*3);
    while(tick>*timer){
        f32 x=rect[0]+rect[1],y=rect[2]+rect[3];
        x=x*frontend_constant(0x800F58B4);y=y*frontend_constant(0x800F58B4);
        ((void (*)(f32,f32,f32,f32))0x800B41FC)(*(f32*)(p+0x5C+tick*8),*(f32*)(p+0x60+tick*8),x,y);
        game=*(u8 *volatile*)0x801A5B44;
        ((void (*)(void*,u32,void*,f32,f32,f32,f32))0x800B44EC)(game+0x210,*(u32*)(p+0x6B0),color,rect[0],rect[2],rect[1],rect[3]);
        tick=(u16)(tick-*(volatile u32*)0x800FC960/20);
    }
    f32 identity=frontend_constant(0x800F58B8);
    ((void (*)(f32,f32,f32,f32))0x800B41FC)(identity,identity,identity,identity);
    game=*(u8 *volatile*)0x801A5B44;
    ((void (*)(void*,u32,void*,f32,f32,f32,f32))0x800B44EC)(game+0x210,*(u32*)(p+0x6B4),color,rect[0],rect[2],rect[1],rect[3]);
}
// 0x80065528, 532 bytes: anchor bomb countdown text to the current player position.
void RenderBombTimer__4COSDUc(void *self,u32 player_index) {
    u8 *p=(u8*)self,*game=*(u8 *volatile*)0x801A5B44;
    u8 *player=*(u8**)(game+0x2D534+player_index*0x38);
    u32 slot=player[0x87BC];u8 *timer=p+slot*0x14;
    u32 *requested=(u32*)(p+0x92C+slot*4);
    if(*requested==0){*(u32*)(timer+0x93C)=0;return;}
    f32 *position=(f32*)(player+0xB2F4);
    if(*(u32*)(timer+0x93C)==0){
        f32 *source=(f32*)(player+0x869C);
        *(f32*)(timer+0x944)=source[0]-position[0];
        f32 raised=source[1]+frontend_constant(0x800F5900);
        *(f32*)(timer+0x948)=raised-position[1];*(f32*)(timer+0x94C)=source[2]-position[2];
        *(u32*)(timer+0x93C)=1;
    }
    f32 point[3]={position[0]+*(f32*)(timer+0x944),position[1]+*(f32*)(timer+0x948),position[2]+*(f32*)(timer+0x94C)},projected[3];
    game=*(u8 *volatile*)0x801A5B44;
    ((void (*)(void*,void*,void*))0x80003918)(projected,game+0x270,point);
    f32 x=projected[0]-frontend_constant(0x800F5904);x=x/frontend_constant(0x800F5908);
    f32 y=projected[1]-frontend_constant(0x800F5910);y=y/frontend_constant(0x800F5914);
    x=x-frontend_constant(0x800F590C);
    u8 text[16];((void (*)(void*,u32,...))0x800825F8)(text,0x800F58FC,(u32)timer[0x940]);
    *(f32*)(p+0x14)=frontend_constant(0x800F590C);*(u32*)(p+0x18)=0;
    ((void (*)(void*,void*,...))0x8000B91C)(p+0x10,text,(f64)x,(f64)y);*requested=0;
}
}

extern "C" void func_800621A4(void *self,u32 player_index) {
    u8 *p=(u8*)self,*game=*(u8 *volatile*)0x801A5B44;
    u8 *player=game+0x520+player_index*0xB400,*timer=p+player_index*0x14;
    u32 *requested=(u32*)(p+0x92C+player_index*4);
    if(*requested==0){*(u32*)(timer+0x93C)=0;return;}
    f32 *position=(f32*)(player+0xB2F4);
    if(*(u32*)(timer+0x93C)==0){
        f32 *source=(f32*)(player+0x869C);
        *(f32*)(timer+0x944)=source[0]-position[0];
        f32 raised=source[1]+*(volatile f32*)0x800F56F0;
        *(f32*)(timer+0x948)=raised-position[1];*(f32*)(timer+0x94C)=source[2]-position[2];
        *(u32*)(timer+0x93C)=1;
    }
    f32 point[3]={position[0]+*(f32*)(timer+0x944),position[1]+*(f32*)(timer+0x948),position[2]+*(f32*)(timer+0x94C)},projected[3];
    game=*(u8 *volatile*)0x801A5B44;
    ((void (*)(void*,void*,void*))0x80003918)(projected,game+0x270,point);
    f32 x=projected[0]-*(volatile f32*)0x800F56F4;x=x / *(volatile f32*)0x800F56F8;
    f32 y=projected[1]-*(volatile f32*)0x800F5700;y=y / *(volatile f32*)0x800F5704;
    x=x - *(volatile f32*)0x800F56FC;
    u8 text[16];((void (*)(void*,u32,...))0x800825F8)(text,0x800F56EC,(u32)timer[0x940]);
    *(f32*)(p+0x14)=*(volatile f32*)0x800F56FC;*(u32*)(p+0x18)=0;
    ((void (*)(void*,void*,...))0x8000B91C)(p+0x10,text,(f64)x,(f64)y);*requested=0;
}

extern "C" void Render__4COSD(void *self) {
    u8 *p=(u8*)self;u32 layout=*(volatile u32*)0x801A5BF4!=0?1:0;
    *(volatile u8*)0x801A5C9C=(u8)layout;
    ((void (*)(void*,u32))0x80060344)(self,*(volatile u8*)0x801A5C9C);
    u32 mode=p[0xA18];
    if(mode==4){((void (*)(void*))0x8005E70C)(self);}
    else if(mode==3){((void (*)(void*))0x8005EE68)(self);}
    else if(mode==5){((void (*)(void*))0x8006573C)(self);}
    else if(mode==2 && *(u32*)(p+0x28)==0){((void (*)(void*))0x800626AC)(self);}
    else if(mode==1 || mode==2){
        if(*(u32*)(p+0xA0C)==0){return;}
        u8 frame=(u8)(p[0x2C]+1);p[0x2C]=frame==36?0:frame;
        u8 *game=*(u8 *volatile*)0x801A5B44,*frontend=*(u8**)(game+0x518);
        if(frontend[0x5BE]==4 && *(u32*)(frontend+0x5CC)==0){
            for(u8 i=0;i<(*(u8 *volatile*)0x801A5B44)[0x2D874];i=(u8)(i+1)){
                ((void (*)(void*,u32,u32))0x8006087C)(self,i,0);
            }
            ((void (*)(void*))0x800623BC)(self);
            for(u8 i=0;i<(*(u8 *volatile*)0x801A5B44)[0x2D874];i=(u8)(i+1)){
                ((void (*)(void*,u32,u32))0x8006087C)(self,i,1);
            }
        }else{
            for(u8 i=0;i!=(*(u8 *volatile*)0x801A5B44)[0x2D875];i=(u8)(i+1)){
                if(((u32*)(p+0x9D8))[i]!=0){
                    u8 age=(u8)(p[0x9E8+i]+1);p[0x9E8+i]=age;
                    if(age==45){((u32*)(p+0x9D8))[i]=0;}
                }
                ((void (*)(void*,u32,u32))0x800635DC)(self,i,0);
            }
            ((void (*)(void*))0x80065898)(self);
            for(u8 i=0;i!=(*(u8 *volatile*)0x801A5B44)[0x2D875];i=(u8)(i+1)){
                ((void (*)(void*,u32,u32))0x800635DC)(self,i,1);
            }
        }
    }
    if(*(u32*)(p+0xA0C)!=0 && p[0xA18]!=2){((void (*)(void*))0x8005FCBC)(self);}
}

extern "C" void ComputeFadeLevels__4COSDUc(void *self,u32 layout) {
    u8 *p=(u8*)self;f32 points[4][3],minimum[7][3],maximum[7][3];u32 count=0;
    for(u32 i=0;i<(*(u8 *volatile*)0x801A5B44)[0x2D874];++i){
        u8 *game=*(u8 *volatile*)0x801A5B44,*player=game+0x520+i*0xB400;
        if(*(u32*)(player+0xB388)!=0){
            ((void (*)(void*,void*,void*))0x80003918)(points[count],game+0x270,player+0xB300);
            f32 x=points[count][0]-*(volatile f32*)0x800F5580;
            x=x / *(volatile f32*)0x800F5584;
            f32 y=points[count][1]-*(volatile f32*)0x800F5588;
            y=y / *(volatile f32*)0x800F558C;
            f32 low=*(volatile f32*)0x800F5590,high=*(volatile f32*)0x800F5594;
            if(x<low){x=low;}if(y<low){y=low;}if(x>high){x=high;}if(y>high){y=high;}
            points[count][0]=x;points[count][1]=y;++count;
        }
    }
    minimum[2][0]=*(volatile f32*)0x800F5598;minimum[2][1]=*(volatile f32*)0x800F5590;
    maximum[2][0]=*(volatile f32*)0x800F559C;maximum[2][1]=*(volatile f32*)0x800F55A0;
    u8 *game=*(u8 *volatile*)0x801A5B44,*fe=*(u8**)(game+0x518);
    u32 begin,end;
    if(fe[0x5BE]==4 && *(u32*)(fe+0x5CC)==0){
        for(u32 i=0;i<4;++i){
            f32 x=(f32)i * *(volatile f32*)0x800F55B0;
            minimum[i+3][0]=x;maximum[i+3][0]=x + *(volatile f32*)0x800F55B0;
            minimum[i+3][1]=*(volatile f32*)0x800F55B4;maximum[i+3][1]=*(volatile f32*)0x800F5594;
        }
        begin=2;end=7;
    }else{
        minimum[0][0]=*(volatile f32*)0x800F5590;minimum[0][1]=*(volatile f32*)0x800F5590;
        maximum[0][0]=*(volatile f32*)0x800F5598;
        u32 constant=*(u32*)(fe+0x5CC)!=0?(layout==0?0x800F55B8:0x800F55BC):(layout==0?0x800F55C0:0x800F55C4);
        maximum[0][1]=*(volatile f32*)constant;
        minimum[1][0]=*(volatile f32*)0x800F5594-maximum[0][0];
        maximum[1][0]=*(volatile f32*)0x800F5594-minimum[0][0];
        minimum[1][1]=minimum[0][1];maximum[1][1]=maximum[0][1];begin=0;end=3;
    }
    for(u32 i=begin;i<end;++i){
        u32 *fade=(u32*)(p+0x98C+i*4);*fade=127;
        for(u32 j=0;j<count;++j){
            u32 result=((u32 (*)(void*,void*,void*,void*))0x80060710)(self,minimum[i],maximum[i],points[j]);
            if(result<*fade){*fade=result;}
        }
    }
}

static u8 *frontend_current_game() {return *(u8 *volatile*)0x801A5B44;}
static u8 *frontend_current_osd() {return *(u8**)(frontend_current_game()+0x2D88C);}

extern "C" void OSD_EventHandler__FUiUiUi(u32 event,u32 first,u32 second) {
    if(event==0x103){
        ((void (*)())0x80029EE8)();u8 *game=frontend_current_game(),*osd=*(u8**)(game+0x2D88C);
        if(*(u32*)(game+0x2D8A8)!=0){osd[0xA18]=5;}
        else if(*(u32*)(game+0x2D8AC)==0){osd[0xA18]=1;}else{osd[0xA19]=1;}
    }else if(event==0x105){
        u8 *game=frontend_current_game();u32 fps=*(volatile u32*)0x800FC960;
        u8 *osd=*(u8**)(game+0x2D88C);
        *(u32*)(osd+0xA10)=first;*(u32*)(osd+0xA14)=second;
        *(u32*)(osd+0x9C4)=0;*(u32*)(osd+0x9D0)=0;*(u16*)(osd+0x9D4)=(u16)(fps*5);
        *(u32*)(osd+0x9C8)=0;*(u32*)(osd+0x9CC)=fps*10;
        u8 mode;
        if(*(u32*)(game+0x2B4)!=0){
            *(u32*)(osd+0x9B8)=fps*12;mode=4;
            u8 *fe=*(u8**)(game+0x518);
            if(fe[0x5BE]==0 && *(u32*)(game+0x2BC)!=0){
                *(u32*)(osd+0x9BC)=game[0x2C9]==0?0:1;
                *(u32*)(osd+0x9C0)=game[0x2C9]==0?1:0;
            }else{*(u32*)(osd+0x9BC)=0;*(u32*)(osd+0x9C0)=0;}
            game=frontend_current_game();fe=*(u8**)(game+0x518);
            if(fe[0x5BE]==0 && *(u32*)(game+0x2BC)==0 && *(u32*)(fe+0x5C8)!=0){
                mode=3;*(u32*)(*(u8**)(game+0x2D88C)+0x9C8)=1;
            }
        }else{*(u32*)(osd+0x9B8)=fps*12;mode=3;}
        osd=frontend_current_osd();if(osd[0xA18]!=2){osd[0xA18]=mode;}else{osd[0xA19]=mode;}
    }else if(event==0x107){
        u8 *osd=frontend_current_osd();
        if(osd[0xA18]!=2){
            osd[0xA19]=osd[0xA18];frontend_current_osd()[0xA18]=2;
            ((void (*)(void*,u32))0x80063178)(frontend_current_osd(),0);
        }
        frontend_current_osd()[0xA1B]=(u8)first;frontend_current_osd()[0xA1A]=(u8)second;
        ((void (*)(void*,u32))0x80006650)(*(void**)(frontend_current_game()+0x4FC),1);
    }else if(event==0x403){
        u8 *game=frontend_current_game(),*osd=*(u8**)(game+0x2D88C);
        ((u32*)(osd+0x9D8))[first]=1;osd[0x9E8+first]=0;
        game=frontend_current_game();osd=*(u8**)(game+0x2D88C);
        ((u32*)(osd+0x9EC))[first]=*(u32*)(game+0x2D534+first*0x38);
        u8 *player=*(u8**)(game+0x2D528+first*0x38);
        ((u32*)(osd+0x9FC))[first]=*(u32*)(player+0xB388)==0?(u32)player:*(u32*)(game+0x2D52C+first*0x38);
    }
}

extern "C" void func_8006093C(void *self,u32 player_index) {
    u8 *p=(u8*)self,*game_at_entry=*(u8 *volatile*)0x801A5B44;
    u8 *player=game_at_entry+0x520+player_index*0xB400,*state=player+0x87BC;
    u8 *bar=p+player_index*0x14;
    if(*(u32*)(state+0x1C)!=0){
        *(f32*)(bar+0x664)=frontend_constant(0x800F55F4);
        u8 frame=(u8)(bar[0x660]+1);bar[0x660]=frame>11?0:frame;return;
    }
    f32 charge=*(f32*)(state+0x18)/frontend_constant(0x800F55F8);
    f32 full=frontend_constant(0x800F55FC);
    if(charge==full && *(u32*)(bar+0x65C)==0){
        *(u32*)(bar+0x65C)=1;
        if((((u8**)(p+0x9EC))[player_index])[0xB3EC]==0){
            u8 *game=game_at_entry;
            if(*(u32*)(game+0x2D8D0)==0 && *(u32*)(game+0x2D8D4)==0){
                u32 first=((u32 (*)(u32))0x8000FFD4)(25),second=((u32 (*)(u32))0x8000FFD4)(26);
                ((void (*)(void*,u32,u32,u32,u32,f32,f32))0x8005FB44)(self,first,second,0,1,
                    frontend_constant(0x800F5600),frontend_constant(0x800F5604));
                game=*(u8 *volatile*)0x801A5B44;u32 temporary[2];
                ((void (*)(void*,u32,u32))0x8007B878)(temporary,*(u32*)(game+0x2D894),0);
                ((void (*)(void*,void*))0x8007C274)(p+0x770,temporary);
                ((void (*)(void*))0x8007C2F0)(temporary);
                *(u32*)(p+0x778)=*(volatile u32*)0x800FC960*5;
            }
        }
    }else if(charge!=full){*(u32*)(bar+0x65C)=0;}
    f32 minimum=frontend_constant(0x800F5608);
    if(charge<minimum){*(f32*)(bar+0x664)=frontend_constant(0x800F55F4);return;}
    f32 step;
    if(charge<full){
        f32 amplitude=(charge-minimum)*frontend_constant(0x800F560C);
        amplitude=amplitude/frontend_constant(0x800F5610);*(f32*)(bar+0x668)=amplitude;
        f32 factor=charge*frontend_constant(0x800F5614);
        f32 divisor=frontend_constant(0x800F5618)-factor;step=amplitude/divisor;
    }else{*(f32*)(bar+0x668)=frontend_constant(0x800F560C);step=frontend_constant(0x800F560C);}
    f32 value=*(f32*)(bar+0x664),amplitude=*(f32*)(bar+0x668);
    if(*(u32*)(bar+0x66C)!=0){
        value=value+step;*(f32*)(bar+0x664)=value;
        if(value>amplitude){*(u32*)(bar+0x66C)=0;*(f32*)(bar+0x664)=*(f32*)(bar+0x668);}
    }else{
        value=value-step;*(f32*)(bar+0x664)=value;
        if(value< -amplitude){*(u32*)(bar+0x66C)=1;*(f32*)(bar+0x664)= -*(f32*)(bar+0x668);}
    }
}

static s32 frontend_trunc_word(f64 value);
// One original fmadds operation. The required generic freestanding target lowers
// __builtin_fmaf to an unavailable library call, so express this PPC primitive.
static f32 frontend_fmadds(f32 x,f32 scale,f32 offset) {
    f32 result;
    asm("fmadds %0,%1,%2,%3" : "=f"(result) : "f"(x),"f"(scale),"f"(offset));
    return result;
}
extern "C" void func_800612E4(void *self,u32 player_index) {
    u8 *p=(u8*)self,*game=*(u8 *volatile*)0x801A5B44,*player=game+0x520+player_index*0xB400;
    u8 *state=player+0x87BC;
    u32 scratch[4];((void (*)(void*,u32,u32))0x80082874)(scratch,0,16);
    u32 team=player[0xB385];scratch[0]=127;scratch[1]=127;scratch[2]=127;
    scratch[3]=((u32*)(p+0x98C))[team+3];u32 color[4]={scratch[0],scratch[1],scratch[2],scratch[3]};
    volatile u8 *layout=(volatile u8*)(0x80182E08+*(volatile u8*)0x801A5C98*0xA8+0x18);
    f32 rect[6];for(u32 i=0;i<6;++i){((u32*)rect)[i]=((volatile u32*)layout)[i];}
    f32 shift=*(volatile f32*)0x80182F58*(f32)player[0xB385];
    f32 value=*(volatile f32*)0x80182F5C+rect[0];rect[0]=value+shift;
    value=*(volatile f32*)0x80182F5C+rect[1];rect[1]=value+shift;
    rect[2]=rect[2]+*(volatile f32*)0x80182F60;rect[3]=rect[3]+*(volatile f32*)0x80182F60;
    game=*(u8 *volatile*)0x801A5B44;
    ((void (*)(void*,u32,void*,f32,f32,f32,f32))0x800B44EC)(game+0x210,((u32*)(p+0x6AC))[player[0xB386]+17],color,rect[0],rect[2],rect[1],rect[3]);
    for(u32 pass=0;pass<2;++pass){
        f32 health=*(f32*)(state+(pass==0?0x2C:0x24));
        f32 width=health*rect[5];width=width / *(volatile f32*)0x800F5670;
        value=rect[0]+rect[4];rect[1]=value+width;
        game=*(u8 *volatile*)0x801A5B44;
        u16 texture=(u16)((u32 (*)(void*,u32))0x800B6C24)(game+0x240,pass==0?0x800F5658:0x800F5660);
        game=*(u8 *volatile*)0x801A5B44;
        u8 image[16];*(u32*)image=(u32)(game+0x240);*(u16*)(image+4)=texture;
        *(u16*)(image+6)=0;*(u16*)(image+8)=0;*(u16*)(image+12)=31;
        s32 integer=frontend_trunc_word((f64)*(f32*)(state+(pass==0?0x2C:0x24)));
        s32 scaled=(s32)((u32)integer*148u);*(u16*)(image+10)=(u16)(scaled/100+93);
        ((void (*)(void*,void*,f32,f32,f32,f32))0x800B42EC)(image,color,rect[0],rect[2],rect[1],rect[3]);
    }
}

extern "C" void func_80061ACC(void *self,u32 player_index) {
    u8 *p=(u8*)self,*game=*(u8 *volatile*)0x801A5B44,*player=game+0x520+player_index*0xB400;
    volatile f32 *rect=(volatile f32*)(0x80182E80+*(volatile u8*)0x801A5C98*0xA8);
    u32 scratch[4];((void (*)(void*,u32,u32))0x80082874)(scratch,0,16);
    scratch[0]=127;scratch[1]=127;scratch[2]=127;scratch[3]=*(u32*)(p+0x994);
    u32 color[4]={scratch[0],scratch[1],scratch[2],scratch[3]};u16 *timer=(u16*)(player+0x87E4);
    if(*timer==0){((f32*)(p+0x5FC))[player_index]=*(volatile f32*)0x800F5688;return;}
    game=*(u8 *volatile*)0x801A5B44;f32 shift=*(volatile f32*)0x800F5688;
    u32 count=game[0x2D874];
    for(u8 i=0;i<count;i=(u8)(i+1)){
        if(i!=player_index){
            u16 other=*(u16*)(game+i*0xB400+0x8D04);
            if(other!=0 && other<*timer){shift=shift+*(volatile f32*)0x800F568C;}
        }
    }
    f32 *previous=(f32*)(p+0x5FC+player_index*4),zero=*(volatile f32*)0x800F5688;
    if(shift==zero && *previous>zero){shift=*previous * *(volatile f32*)0x800F5690;*previous=shift;}
    else{*previous=shift;}
    game=*(u8 *volatile*)0x801A5B44;
    ((void (*)(void*,u32,void*,f32,f32,f32,f32))0x800B44EC)(game+0x210,*(u32*)(p+0x6AC),color,rect[0]+shift,rect[2],rect[1]+shift,rect[3]);
    u16 tick=(u16)(*(volatile u32*)0x800FC960*3);
    while(tick>*timer){
        f32 x=rect[0]+rect[1],y=rect[2]+rect[3];
        x=frontend_fmadds(x,*(volatile f32*)0x800F5694,shift);y=y * *(volatile f32*)0x800F5694;
        ((void (*)(f32,f32,f32,f32))0x800B41FC)(*(f32*)(p+0x5C+tick*8),*(f32*)(p+0x60+tick*8),x,y);
        game=*(u8 *volatile*)0x801A5B44;
        ((void (*)(void*,u32,void*,f32,f32,f32,f32))0x800B44EC)(game+0x210,*(u32*)(p+0x6B0),color,rect[0]+shift,rect[2],rect[1]+shift,rect[3]);
        tick=(u16)(tick-*(volatile u32*)0x800FC960/20);
    }
    ((void (*)(f32,f32,f32,f32))0x800B41FC)(zero,zero,zero,zero);
    game=*(u8 *volatile*)0x801A5B44;
    ((void (*)(void*,u32,void*,f32,f32,f32,f32))0x800B44EC)(game+0x210,*(u32*)(p+0x6B4),color,rect[0]+shift,rect[2],rect[1]+shift,rect[3]);
}

extern "C" void Reset__4COSD(void *self) {
    u8 *p=(u8*)self,*game=frontend_current_game();
    p[0xA18]=*(u32*)(game+0x2D8A8)!=0?5:0;
    game=frontend_current_game();*(u32*)(p+0x4C)=0;*(u32*)(p+0x48)=128;
    *(u32*)(p+0x10)=*(u32*)(game+0x514)+0x10;*(u32*)(p+0x9A8)=0;*(u32*)(p+0x3C)=0;
    *(u32*)(p+0x30)=128;*(u32*)(p+0x34)=128;*(u32*)(p+0x38)=128;
    *(u32*)(p+0x40)=128;*(u32*)(p+0x44)=128;*(u32*)(p+0x9AC)=1;
    *(u32*)(p+0x54)=4;*(u32*)(p+0x50)=4;
    u32 clock=((u32 (*)())0x80029FF0)();*(u32*)(p+0x58)=clock+*(volatile u32*)0x800FC960*4;
    for(u8 group=0;group!=frontend_current_game()[0x2D875];group=(u8)(group+1)){
        u8 *bar=p+group*0x14;
        ((u32*)(p+0x9D8))[group]=0;*(u32*)(bar+0x60C)=0;*(u32*)(bar+0x65C)=0;
        *(f32*)(bar+0x664)=*(volatile f32*)0x800F54FC;
        ((u32*)(p+0x92C))[group]=0;*(u32*)(bar+0x93C)=0;
        for(u8 i=0;i!=frontend_current_game()[0x2D521+group*0x38];i=(u8)(i+1)){
            game=frontend_current_game();u8 *player=*(u8**)(game+0x2D528+group*0x38+i*4);
            u8 head=player[0xB383];if(head==2 && player[0x8743]==2){head=11;}
            game=frontend_current_game();player=*(u8**)(game+0x2D528+group*0x38+i*4);
            ((void (*)(void*,u32,u32))0x8005FA34)(self,player[0xB382],head);
        }
    }
    p[0x7F1]=0;p[0x7F0]=0;*(u32*)(p+0x7EC)=0;
    static const u32 destinations[27]={0x6AC,0x6B0,0x6B4,0x6B8,0x6BC,0x6C0,
        0x6D0,0x6D4,0x6D8,0x6DC,0x6CC,0x6E0,0x6E4,0x6E8,0x6EC,0x6F0,
        0x6F4,0x6F8,0x6FC,0x700,0x704,0x708,0x70C,0x710,0x714,0x718,0x71C};
    for(u32 i=0;i<27;++i){
        game=frontend_current_game();
        *(u32*)(p+destinations[i])=((u32 (*)(void*,u32))0x800B6C24)(game+0x210,0x800F5404+i*8);
    }
    bool red=*(volatile u32*)0x801A5BFC!=0;game=frontend_current_game();
    *(u32*)(p+0x6C4)=((u32 (*)(void*,u32))0x800B6C24)(game+0x210,red?0x800F54DC:0x800F54EC);
    game=frontend_current_game();
    *(u32*)(p+0x6C8)=((u32 (*)(void*,u32))0x800B6C24)(game+0x210,red?0x800F54E4:0x800F54F4);
    game=frontend_current_game();((void (*)(void*,void*))0x8007B9F8)(*(void**)(game+0x2D894),p+0x770);
    *(u32*)(p+0x778)=0;
}

extern "C" void InitialisePauseMenu__4COSDUc(void *self,u32 mode) {
    u8 *p=(u8*)self;p[0x77E]=0;p[0x77C]=(u8)mode;
    if(mode<=2){
        p[0x77D]=3;
        if(mode==0){
            u32 text=((u32 (*)(u32))0x8000FFD4)(0x9B);
            ((void (*)(void*,u32,...))0x800825F8)(p+0x77F,0x800F5788,text);
            text=((u32 (*)(u32))0x8000FFD4)(0x9E);
            ((void (*)(void*,u32,...))0x800825F8)(p+0x798,0x800F5788,text);
            text=((u32 (*)(u32))0x8000FFD4)(0x9C);
            ((void (*)(void*,u32,...))0x800825F8)(p+0x7B1,0x800F5788,text);
        }else if(mode==1){
            u8 *audio=*(u8**)(frontend_current_game()+0x2D894);
            f32 music=*(f32*)audio * *(volatile f32*)0x800F57A8;
            f32 effects=*(f32*)(audio+4) * *(volatile f32*)0x800F57A8;
            u32 text=((u32 (*)(u32))0x8000FFD4)(0x99);
            ((void (*)(void*,u32,...))0x800825F8)(p+0x77F,0x800F576C,text,(f64)effects);
            text=((u32 (*)(u32))0x8000FFD4)(0x9A);
            ((void (*)(void*,u32,...))0x800825F8)(p+0x798,0x800F576C,text,(f64)music);
            text=((u32 (*)(u32))0x8000FFD4)(0x6B);
            ((void (*)(void*,u32,...))0x800825F8)(p+0x7B1,0x800F5788,text);
        }else{
            u32 text=((u32 (*)(u32))0x8000FFD4)(0x9F);
            ((void (*)(void*,u32))0x80082AD4)(p+0x77F,text);
            text=((u32 (*)(u32))0x8000FFD4)(0x2E);
            ((void (*)(void*,u32))0x80082AD4)(p+0x798,text);
            text=((u32 (*)(u32))0x8000FFD4)(0x2F);
            ((void (*)(void*,u32))0x80082AD4)(p+0x7B1,text);
        }
        *(f32*)(p+0x7D4)=*(volatile f32*)0x800F5798;
        *(f32*)(p+0x7D8)=*(volatile f32*)0x800F579C;
        *(f32*)(p+0x7DC)=*(volatile f32*)0x800F57A0;
        for(u32 i=0;i<p[0x77D];++i){
            f32 width=((f32 (*)(u32,void*,f32))0x8000BC6C)(*(u32*)(p+0x10),p+0x77F+i*25,*(volatile f32*)0x800F57A4);
            width=width * *(volatile f32*)0x800F578C;
            ((f32*)(p+0x7E0))[i]=width;
            if(width>*(volatile f32*)0x800F5790){((f32*)(p+0x7E0))[i]=*(volatile f32*)0x800F5790;}
            else if(width<*(volatile f32*)0x800F5794){((f32*)(p+0x7E0))[i]=*(volatile f32*)0x800F5794;}
        }
        if(mode==2){p[0x77E]=2;}
    }
    p[0x21]=0;p[0x20]=1;
}

static void frontend_select_level(void *self,f32 x,f32 y,f32 z,bool previous) {
    u8 *p=(u8*)self;if(p[0x1B1]!=0){return;}
    u8 *game=frontend_current_game(),*fe=*(u8**)(game+0x518);p[0x1B2]=fe[0x5BD];
    game=frontend_current_game();fe=*(u8**)(game+0x518);
    if(fe[0x5BE]==0 && *(u32*)(game+0x2D8C8)==0){
        u32 character=fe[0x56B];
        while(true){
            u8 level=p[0x1B2];
            if(previous){if(level==0){level=13;}level=(u8)(level-1);}
            else{level=(u8)(level+1);if(level==13){level=0;}}
            p[0x1B2]=level;
            s32 unlocked=((s32 (*)(u32,u32))0x80029764)(character,level);
            if(unlocked!=0 || p[0x1B2]==10 || p[0x1B2]==12){break;}
        }
    }else{
        while(true){
            u8 level=p[0x1B2];
            if(previous){if(level==0){level=13;}level=(u8)(level-1);}
            else{level=(u8)(level+1);if(level==13){level=0;}}
            p[0x1B2]=level;bool blocked=false;
            if(level==10 || level==12){
                fe=*(u8**)(frontend_current_game()+0x518);
                for(u8 group=0;group<fe[0x5BC];group=(u8)(group+1)){
                    for(u8 i=0;i<fe[0x563+group*0x17];i=(u8)(i+1)){
                        if(fe[0x560+group*0x17+i]!=0){blocked=true;}
                    }
                }
            }
            if(((volatile u32*)0x801A5BB8)[level]!=0 && !blocked){break;}
        }
    }
    fe=*(u8**)(frontend_current_game()+0x518);u32 level=p[0x1B2];
    if(level==fe[0x5BD]){return;}
    p[0x1B1]=1;p[0x1B3]=previous?0:1;
    u8 *a=**(u8***)(p+0x74+level*4),*b=**(u8***)(p+0xA8+level*4),*c=**(u8***)(p+0xDC+level*4);
    f32 widths[3]={(*(f32*)(a+0x10)-*(f32*)a) * *(f32*)(a+0x2C),
        (*(f32*)(b+0x10)-*(f32*)b) * *(f32*)(b+0x2C),
        (*(f32*)(c+0x10)-*(f32*)c) * *(f32*)(c+0x2C)};
    f32 scale=*(volatile f32*)(previous?0x800F1514:0x800F150C);
    f32 dx=frontend_fmadds(widths[0],scale,x),dy=frontend_fmadds(widths[1],scale,y),dz=frontend_fmadds(widths[2],scale,z);
    f32 duration=*(volatile f32*)(previous?0x800F1518:0x800F1510);
    f32 old_x=*(f32*)(p+0x154),old_y=*(f32*)(p+0x16C),old_z=*(f32*)(p+0x184);
    *(f32*)(p+0x1A0)=duration;
    *(f32*)(p+0x198)=(previous?-dz:dz)/duration;
    *(f32*)(p+0x190)=(previous?-dx:dx)/duration;
    *(f32*)(p+0x194)=(previous?-dy:dy)/duration;
    *(f32*)(p+0x148)=old_x+x;*(f32*)(p+0x160)=old_y+y;*(f32*)(p+0x178)=old_z+z;
    *(f32*)(p+0x154)=previous?dx:-dx;*(f32*)(p+0x16C)=previous?dy:-dy;*(f32*)(p+0x184)=previous?dz:-dz;
    ((void (*)(void*,u32))0x800138D0)(self,0);
    ((void (*)(void*,u32))0x8007AAAC)(*(void**)(frontend_current_game()+0x2D894),4);
    ((void (*)(void*))0x8007ABA0)(*(void**)(frontend_current_game()+0x2D894));
}
extern "C" void selectNextLevel__9FE_CLevelfff(void *self,f32 x,f32 y,f32 z) {frontend_select_level(self,x,y,z,false);}
extern "C" void func_80013C78(void *self,f32 x,f32 y,f32 z) {frontend_select_level(self,x,y,z,true);}

extern "C" void func_80015A94(void *self) {
    u8 *p=(u8*)self;p[0x432]=0;
    // Five attract/demo presets. Unmentioned roster bytes retain their prior values.
    static const u32 offsets[]={0x25c,0x25d,0x25e,0x261,0x262,0x266,0x269,0x26c,0x26f,0x272,0x275,0x278,0x279,0x27d,0x280,0x283,0x286,0x289,0x2ba,0x2bb,0x2bc,0x2bd,0x2bf,0x2c0,0x2c1,0x2c4,0x2c5,0x2c7,0x2c8,0x2ca,0x2cb,0x2cd,0x2ce,0x2d0,0x2d1,0x2d3,0x2d4,0x2d6,0x2d7,0x2d8,0x2db,0x2dc,0x2de,0x2df,0x2e1,0x2e2,0x2e4,0x2e5,0x2e7,0x2e8,0x318,0x319,0x31a,0x31d,0x31e,0x322,0x325,0x328,0x32b,0x32e,0x331,0x334,0x335,0x339,0x33c,0x33f,0x342,0x345,0x348,0x34b,0x34c,0x350,0x353,0x356,0x359,0x35c,0x376,0x377,0x378,0x37b,0x37c,0x380,0x383,0x386,0x389,0x38c,0x38f,0x392,0x393,0x397,0x39a,0x39d,0x3a0,0x3a3,0x3d4,0x3d5,0x3d6,0x3d9,0x3da,0x3de,0x3e1,0x3e4,0x3e7,0x3ea,0x3ed,0x3f0,0x3f1,0x3f5,0x3f8,0x3fb,0x3fe,0x401,0x404,0x407,0x408,0x40c,0x40f,0x412,0x415,0x418,0x41b,0x41e,0x41f,0x423,0x426,0x429,0x42c,0x42f};
    static const u8 values[]={0,2,1,1,3,0,0,99,0,0,1,1,3,0,1,99,1,1,6,2,1,1,2,3,3,0,0,6,2,99,99,0,1,0,0,1,1,2,3,3,0,0,4,5,99,99,2,3,1,1,2,3,1,1,3,0,6,99,0,0,1,1,3,0,3,99,1,1,1,1,3,0,1,99,2,2,3,2,1,1,3,0,2,99,0,0,1,1,3,0,0,99,1,1,9,4,1,1,3,0,5,99,0,0,1,1,3,0,3,99,1,1,1,1,3,0,4,99,2,2,1,1,3,0,6,99,3,3};
    for(u32 i=0;i<128;++i){p[offsets[i]]=values[i];}
}

extern "C" void func_80013FC4(void *self,u32 deleting) {
    func_80013F80(self);
    if((deleting&1)!=0){((void (*)(void*))0x800C6FC8)(self);}
}

static u32 frontend_screen_call(u8 *self,u32 state,u32 slot) {
    u8 *screen=((u8**)(self+4))[state],*v=*(u8**)(screen+0x1C);
    return ((u32 (*)(void*))*(u32*)(v+slot+4))(screen+*(s16*)(v+slot));
}
extern "C" s32 func_80014FC4(void *self) {
    u8 *p=(u8*)self;u32 saved_previous=*(u32*)(p+0x5E0);
    if(*(u32*)(p+0x5C)!=0){
        if(*(u32*)(p+0x60)!=0){
            u32 next=*(u32*)(p+0x64);*(u32*)(p+0x5C)=0;*(u32*)(p+0x60)=0;*(u32*)p=next;
            frontend_screen_call(p,next,0x30);
        }else{
            u32 fade=((u32 (*)(void*))0x80009F3C)(*(void**)(frontend_current_game()+0x2D890));
            if(fade==0){*(u32*)(p+0x5C)=0;}
            fade=((u32 (*)(void*))0x80009F3C)(*(void**)(frontend_current_game()+0x2D890));
            if(fade>127){
                ((void (*)(void*))0x80009E54)(*(void**)(frontend_current_game()+0x2D890));
                *(u32*)p=*(u32*)(p+0x64);frontend_screen_call(p,*(u32*)p,0x30);
                if(*(u32*)p==11){
                    u32 previous=*(u32*)(p+0x5E0);
                    if(previous==4){((void (*)(u32))0x8001F108)(*(u32*)(p+0x30));}
                    else if(previous==16 || previous==12){((void (*)(u32))0x8001F0C4)(*(u32*)(p+0x30));}
                }
            }
        }
        return 0;
    }
    u32 next=frontend_screen_call(p,*(u32*)p,0x28);
    if(next==*(u32*)p){return 0;}
    *(u32*)(p+0x5E0)=*(u32*)p;*(u32*)(p+0x64)=next;s32 starting_game=0;
    if(next==4){
        ((void (*)())0x80029ED8)();u8 *fe=*(u8**)(frontend_current_game()+0x518);
        fe[0x56B]=0;fe[0x568]=0;fe[0x56C]=99;fe[0x563]=1;
        fe[0x582]=1;fe[0x57F]=0;fe[0x583]=99;fe[0x57A]=1;*(u32*)(fe+0x5CC)=0;
    }else if(next==11 || next==14){
        if(next==11){((void (*)(void*,u32))0x8000668C)(*(void**)(frontend_current_game()+0x4FC),1);}
        ((void (*)())0x80029ED8)();
    }else if(next==22){
        *(u32*)(p+0x5E0)=saved_previous;u8 *game=frontend_current_game();
        *(u32*)(*(u8**)(game+0x2D88C)+0xA0C)=*(u32*)(p+0x5D8);
        if(*(volatile u32*)0x801A5BF8!=0){((void (*)(u32))0x80046A94)(0);}
        else{((void (*)())0x80046B44)();}
        game=frontend_current_game();u8 *fe=*(u8**)(game+0x518);fe[0x5BF]=0;*(u32*)(game+0x2D8A8)=0;
        u32 mode=p[0x5BE];
        if(mode==0){
            fe[0x560]=0;fe[0x577]=1;fe[0x56C]=99;fe[0x563]=1;fe[0x583]=99;fe[0x57A]=1;fe[0x564]=3;
            u32 difficulty=*(volatile u8*)0x801A5C15;
            if(difficulty<=2){fe[0x57B]=difficulty==0?0:(difficulty==1?2:5);}
            fe=*(u8**)(frontend_current_game()+0x518);
            if(fe[0x5BD]==8){
                s32 opponent=((s32 (*)(u32,u32))0x8002957C)(fe[0x56B],8);
                fe=*(u8**)(frontend_current_game()+0x518);
                if(opponent==8){fe[0x5BF]=2;fe[0x57A]=2;fe[0x578]=1;fe[0x58C]=1;fe[0x589]=2;}
                else{fe[0x5BF]=1;}
            }
        }else if(mode==2){
            fe[0x56E]=0;fe[0x56F]=1;fe[0x585]=99;fe[0x586]=99;
            fe[0x560]=0;fe[0x561]=0;fe[0x577]=1;fe[0x578]=1;
        }else if(mode==5){
            u32 demo=p[0x432];fe[0x5BD]=p[0x25C+demo*0x5E];fe[0x5BC]=p[0x25D+demo*0x5E];
            for(u8 group=0;group<p[0x25D+p[0x432]*0x5E];group=(u8)(group+1)){
                u8 *source=p+0x25E + p[0x432]*0x5E + group*0x17,*dest=p+0x560+group*0x17;
                for(u32 i=0;i<23;++i){dest[i]=source[i];}
            }
            u8 following=(u8)(p[0x432]+1);p[0x432]=following==5?0:following;
            game=frontend_current_game();*(u32*)(game+0x2D8A8)=1;
            *(u32*)(*(u8**)(game+0x518)+0x5CC)=0;*(u32*)(*(u8**)(game+0x2D88C)+0xA0C)=0;
        }else if(mode!=4){fe[0x56E]=0;fe[0x56F]=0;fe[0x585]=1;fe[0x586]=1;}
        starting_game=1;
    }
    if(*(u32*)p==3 && next==20){*(u32*)(p+0x60)=1;*(u32*)(p+0x5C)=1;}
    else{
        ((void (*)(void*))0x80009E30)(*(void**)(frontend_current_game()+0x2D890));
        *(u32*)(p+0x60)=0;*(u32*)(p+0x5C)=1;
    }
    return starting_game;
}

// Batch 05: linked menu navigation and frontend widget lifecycle.
extern "C" void func_80014024(void *self,void *item) {
    u8 *p=(u8*)self,*node=(u8*)item;
    if(*(u32*)(p+0x10)==0){
        *(u32*)(node+0x6C)=0;*(u32*)(node+0x68)=0;
        *(u8**)(p+0x14)=node;*(u8**)(p+0x10)=node;
    }else{
        *(u8**)(*(u8**)(p+0x14)+0x68)=node;*(u32*)(node+0x68)=0;
        *(u8**)(node+0x6C)=*(u8**)(p+0x14);*(u8**)(p+0x14)=node;
    }
}
static void frontend_move_menu(void *self,u32 slot,bool previous) {
    ((void (*)(void*,u32))0x8007AAAC)(*(void**)(frontend_current_game()+0x2D894),5);
    u8 *p=(u8*)self;u8 **selected=(u8**)p;
    if(*(u32*)(p+0x18)!=0){selected+=slot;}
    u32 link=previous?0x6C:0x68;u8 *node=*(u8**)(*selected+link);
    while(node!=0){
        if(*(u32*)(node+0x48)!=0 && *(u32*)(node+0x50)==0){
            *(u32*)(node+0x4C)=1;*(u32*)(*selected+0x4C)=0;*selected=node;return;
        }
        node=*(u8**)(node+link);
    }
    node=*(u8**)(p+(previous?0x14:0x10));
    while(node!=*selected){
        if(*(u32*)(node+0x48)!=0 && *(u32*)(node+0x50)==0){
            *(u32*)(node+0x4C)=1;*(u32*)(*selected+0x4C)=0;*selected=node;return;
        }
        node=*(u8**)(node+link);
    }
}
extern "C" void func_80014064(void *self,u32 slot) {frontend_move_menu(self,slot,false);}
extern "C" void func_800141C8(void *self,u32 slot) {frontend_move_menu(self,slot,true);}
extern "C" void func_80015D80(void *self) {
    u8 *p=(u8*)self;
    for(u8 i=0;i<8;i=(u8)(i+1)){*(u16*)(p+0x2CC+i*4)=*(volatile u16*)0x800F16CC;}
    p[0x2F1]=0;p[0x2F0]=0;*(u32*)(p+0x2EC)=0;
}
extern "C" void func_80015DC0(void *self) {
    u8 *p=(u8*)self,*first=p+0x20,*second=p+0xB0,*third=p+0x140;
    ((void (*)(void*,u32))0x8001083C)(first,0x6D);
    ((void (*)(void*,u32))0x80010844)(first,0x24);
    ((void (*)(void*,f32))0x80010E74)(first,*(volatile f32*)0x800F16D0);
    f32 x=*(volatile f32*)0x800F16D4;
    *(f32*)(p+0x5C)=x;*(f32*)(p+0x60)=*(volatile f32*)0x800F16D8;
    ((void (*)(void*,u32))0x8001084C)(first,1);
    ((void (*)(void*,u32))0x8001083C)(second,0x7B);
    ((void (*)(void*,u32))0x80010844)(second,0x24);
    ((void (*)(void*,f32))0x80010E74)(second,*(volatile f32*)0x800F16D0);
    *(f32*)(p+0xEC)=x;*(f32*)(p+0xF0)=*(volatile f32*)0x800F16DC;
    ((void (*)(void*,u32))0x8001084C)(second,1);
    ((void (*)(void*,u32,u32))0x80011420)(third,0x24,0x6E);
    *(u32*)(p+0x188)=0;*(u32*)(p+0x184)=1;
    u8 *v=*(u8**)(p+0x1C);
    ((void (*)(void*,void*))*(u32*)(v+0x3C))(p+*(s16*)(v+0x38),first);
    v=*(u8**)(p+0x1C);((void (*)(void*,void*))*(u32*)(v+0x3C))(p+*(s16*)(v+0x38),second);
    v=*(u8**)(p+0x1C);((void (*)(void*,void*))*(u32*)(v+0x3C))(p+*(s16*)(v+0x38),third);
    v=*(u8**)(p+0x1C);((void (*)(void*,void*,u32))*(u32*)(v+0x54))(p+*(s16*)(v+0x50),first,0);
    v=*(u8**)(p+0x1C);((void (*)(void*,void*,u32))*(u32*)(v+0x54))(p+*(s16*)(v+0x50),first,1);
    v=*(u8**)(p+0x1C);((void (*)(void*))*(u32*)(v+0x34))(p+*(s16*)(v+0x30));
}

extern "C" void RenderHead2__4COSDUc(void *self,u32 player_index) {
    u8 *p=(u8*)self,*game=frontend_current_game();
    if(*(u32*)(*(u8**)(game+0x518)+0x5CC)==0){return;}
    u32 layout=*(volatile u8*)0x801A5C9C;
    f32 big[6],rect[6];volatile f32 *small=(volatile f32*)(0x80182FD8+layout*0xD8);
    for(u32 i=0;i<6;++i){((u32*)big)[i]=((volatile u32*)(0x80182FC0+layout*0xD8))[i];}
    u32 scratch[4];((void (*)(void*,u32,u32))0x80082874)(scratch,0,16);
    scratch[0]=127;scratch[1]=127;scratch[2]=127;scratch[3]=((u32*)(p+0x98C))[player_index];
    u32 color[4]={scratch[0],scratch[1],scratch[2],scratch[3]};
    u32 character=(*(u8**)(p+0x9FC+player_index*4))[0xB382];
    f32 dx=*(f32*)(p+0x750+character*8),dy=*(f32*)(p+0x754+character*8);
    big[1]=big[1]+dx;big[0]=big[0]+dx;big[3]=big[3]+dy;big[2]=big[2]+dy;
    if(((u32*)(p+0x9D8))[player_index]!=0){
        u32 age=p[0x9E8+player_index];
        if(age<=21){
            f32 height=big[2]-big[3],width=big[1]-big[0];
            f32 time=(f32)age / *(volatile f32*)0x800F58A8;
            rect[3]=frontend_fmadds(time,big[3]-small[3],small[3]);
            rect[0]=frontend_fmadds(time,big[0]-small[0],small[0]);
            time=(f32)age / *(volatile f32*)0x800F58AC;
            f32 remaining=*(volatile f32*)0x800F58B0-time;
            f32 bottom=frontend_fmadds(time,height,rect[3]);
            rect[2]=frontend_fmadds(remaining,small[2]-small[3],bottom);
            f32 right=frontend_fmadds(time,width,rect[0]);
            rect[1]=frontend_fmadds(remaining,small[1]-small[0],right);
        }else if(age<=29){
            f32 time=(f32)age / *(volatile f32*)0x800F58A8;
            rect[3]=frontend_fmadds(time,big[3]-small[3],small[3]);
            rect[0]=frontend_fmadds(time,big[0]-small[0],small[0]);
            f32 right=rect[0]+big[1],bottom=rect[3]+big[2];
            rect[1]=right-big[0];rect[2]=bottom-big[3];
        }else{for(u32 i=0;i<6;++i){((u32*)rect)[i]=((u32*)big)[i];}}
    }else{for(u32 i=0;i<6;++i){((u32*)rect)[i]=((volatile u32*)small)[i];}}
    if(player_index==1){rect[0]=*(volatile f32*)0x800F58B0-rect[0];rect[1]=*(volatile f32*)0x800F58B0-rect[1];}
    game=frontend_current_game();
    ((void (*)(void*,u32,void*,f32,f32,f32,f32))0x800B44EC)(game+0x210,((u32*)(p+0x720))[character*3],color,rect[0],rect[2],rect[1],rect[3]);
}

extern "C" void RenderHead1__4COSDUc(void *self,u32 player_index) {
    u8 *p=(u8*)self;u32 layout=*(volatile u8*)0x801A5C9C;
    f32 big[6],rect[6];volatile f32 *small=(volatile f32*)(0x80182FD8+layout*0xD8),*middle=(volatile f32*)(0x80182FF0+layout*0xD8);
    for(u32 i=0;i<6;++i){((u32*)big)[i]=((volatile u32*)(0x80182FC0+layout*0xD8))[i];}
    u32 scratch[4];((void (*)(void*,u32,u32))0x80082874)(scratch,0,16);
    scratch[0]=127;scratch[1]=127;scratch[2]=127;scratch[3]=((u32*)(p+0x98C))[player_index];
    u32 color[4]={scratch[0],scratch[1],scratch[2],scratch[3]};
    u8 *player=*(u8**)(p+0x9EC+player_index*4);u32 character=player[0xB382];
    f32 dx=*(f32*)(p+0x750+character*8),dy=*(f32*)(p+0x754+character*8);
    big[1]=big[1]+dx;big[0]=big[0]+dx;big[3]=big[3]+dy;big[2]=big[2]+dy;
    if(((u32*)(p+0x9D8))[player_index]!=0){
        u32 age=p[0x9E8+player_index];
        if(age<=21){
            f32 time=(f32)age / *(volatile f32*)0x800F5880;
            for(u32 i=0;i<4;++i){rect[i]=frontend_fmadds(middle[i]-big[i],time,big[i]);}
        }else if(age<=29){
            f32 time=(f32)age - *(volatile f32*)0x800F5880;time=time * *(volatile f32*)0x800F5884;
            rect[2]=frontend_fmadds(small[2]-middle[2],time,middle[2]);
            rect[1]=frontend_fmadds(small[1]-middle[1],time,middle[1]);
            rect[0]=rect[1]+(middle[0]-middle[1]);rect[3]=rect[2]+(middle[3]-middle[2]);
        }else{
            f32 time=(f32)age - *(volatile f32*)0x800F5888;time=time / *(volatile f32*)0x800F588C;
            f32 remaining=*(volatile f32*)0x800F5890-time;
            rect[1]=small[1];rect[2]=small[2];
            f32 top=frontend_fmadds(time,small[3]-small[2],small[2]);
            rect[3]=frontend_fmadds(remaining,middle[3]-middle[2],top);
            f32 left=frontend_fmadds(time,small[0]-small[1],small[1]);
            rect[0]=frontend_fmadds(remaining,middle[0]-middle[1],left);
        }
    }else{for(u32 i=0;i<6;++i){((u32*)rect)[i]=((u32*)big)[i];}}
    if(player_index==1){rect[0]=*(volatile f32*)0x800F5890-rect[0];rect[1]=*(volatile f32*)0x800F5890-rect[1];}
    player=*(u8**)(p+0x9EC+player_index*4);u32 expression=0;
    if(*(u32*)(player+0x87D8)!=0){expression=1;}
    else{f32 change=*(f32*)(player+0x87E0)-*(f32*)(player+0x87E8);if((f64)change<*(volatile f64*)0x800F5898){expression=2;}}
    u8 *game=frontend_current_game();
    ((void (*)(void*,u32,void*,f32,f32,f32,f32))0x800B44EC)(game+0x210,((u32*)(p+0x720))[character*3+expression],color,rect[0],rect[2],rect[1],rect[3]);
}

extern "C" void RenderWeaponPowerUp__4COSDUc(void *self,u32 player_index) {
    u8 *p=(u8*)self,*game=frontend_current_game();u32 color[4];
    for(u32 i=0;i<4;++i){color[i]=((volatile u32*)0x800F5800)[i];}
    u8 *player=*(u8**)(game+0x2D534+player_index*0x38),*state=player+0x87C8,*bar=p+player_index*0x14;
    if(state[8]==0){*(u32*)(bar+0x60C)=0;return;}
    if(*(u32*)(bar+0x60C)==0){
        f32 *position=(f32*)(player+0xB2F4),*source=(f32*)(player+0x869C);
        *(f32*)(bar+0x614)=source[0]-position[0];
        f32 raised=source[1]+*(volatile f32*)0x800F58BC;
        *(f32*)(bar+0x618)=raised-position[1];*(f32*)(bar+0x61C)=source[2]-position[2];
        *(u32*)(bar+0x60C)=1;bar[0x610]=0;
    }
    u8 frame=(u8)(bar[0x610]+1);bar[0x610]=frame==40?0:frame;
    f32 value=*(f32*)state,threshold=*(volatile f32*)0x800F58C0;
    if(value<threshold){
        f32 alpha=value * *(volatile f32*)0x800F58C4;alpha=alpha/threshold;
        f64 boundary=*(volatile f64*)0x800F58C8;
        color[3]=(f64)alpha>=boundary?((u32)frontend_trunc_word((f64)alpha-boundary)^0x80000000):(u32)frontend_trunc_word((f64)alpha);
    }
    f32 *position=(f32*)(player+0xB2F4);
    f32 point[3]={position[0]+*(f32*)(bar+0x614),position[1]+*(f32*)(bar+0x618),position[2]+*(f32*)(bar+0x61C)},projected[3];
    game=frontend_current_game();((void (*)(void*,void*,void*))0x80003918)(projected,game+0x270,point);
    f32 y=projected[1]-*(volatile f32*)0x800F58D8;y=y / *(volatile f32*)0x800F58DC;
    f32 x=projected[0]-*(volatile f32*)0x800F58D0;x=x / *(volatile f32*)0x800F58D4;
    f32 width=*(volatile f32*)0x800F58E0,end_y=y+*(volatile f32*)0x800F58E4;
    game=frontend_current_game();
    ((void (*)(void*,u32,void*,f32,f32,f32,f32))0x800B44EC)(game+0x210,*(u32*)(p+0x6B8),color,x,y,x+width,end_y);
    u8 region[16];*(u32*)region=(u32)(frontend_current_game()+0x210);
    *(u16*)(region+4)=*(u16*)(p+0x6BE);*(u16*)(region+6)=0;*(u16*)(region+8)=0;*(u16*)(region+12)=7;
    f32 scaled=*(f32*)state * *(volatile f32*)0x800F58E8;scaled=scaled / *(volatile f32*)0x800F58EC;
    *(u16*)(region+10)=(u16)((u32)frontend_trunc_word((f64)scaled)+2);
    scaled=*(f32*)state * *(volatile f32*)0x800F58E8;scaled=scaled / *(volatile f32*)0x800F58EC;
    scaled=scaled+*(volatile f32*)0x800F58F0;scaled=scaled*width;scaled=scaled / *(volatile f32*)0x800F58F4;
    f32 end_x=x+scaled;
    ((void (*)(void*,void*,f32,f32,f32,f32))0x800B42EC)(region,color,x,y,end_x,end_y);
    u32 pixels=*(u16*)(region+10);
    if((u32)(pixels-30)<=29){
        if(bar[0x610]<=19){
            *(u16*)(region+4)=*(u16*)(p+0x6C2);*(u16*)(region+10)=31;
            ((void (*)(void*,void*,f32,f32,f32,f32))0x800B42EC)(region,color,x,y,x+*(volatile f32*)0x800F58F8,end_y);
        }
    }else if(pixels>59 && bar[0x610]<=19){
        *(u16*)(region+4)=*(u16*)(p+0x6C2);
        ((void (*)(void*,void*,f32,f32,f32,f32))0x800B42EC)(region,color,x,y,end_x,end_y);
    }
}

extern "C" void func_80061DA4(void *self,u32 player_index) {
    u8 *p=(u8*)self,*game=frontend_current_game();u32 color[4];
    for(u32 i=0;i<4;++i){color[i]=((volatile u32*)0x800F5698)[i];}
    u8 *player=game+0x520+player_index*0xB400,*state=player+0x87C8,*bar=p+player_index*0x14;
    if(state[8]==0){*(u32*)(bar+0x60C)=0;return;}
    if(*(u32*)(bar+0x60C)==0){
        f32 *position=(f32*)(player+0xB2F4),*source=(f32*)(player+0x869C);
        *(f32*)(bar+0x614)=source[0]-position[0];
        f32 raised=source[1]+*(volatile f32*)0x800F56A8;
        *(f32*)(bar+0x618)=raised-position[1];*(f32*)(bar+0x61C)=source[2]-position[2];
        *(u32*)(bar+0x60C)=1;bar[0x610]=0;
    }
    u8 frame=(u8)(bar[0x610]+1);bar[0x610]=frame==40?0:frame;
    f32 value=*(f32*)state,threshold=*(volatile f32*)0x800F56AC;
    if(value<threshold){
        f32 alpha=value * *(volatile f32*)0x800F56B0;alpha=alpha/threshold;
        f64 boundary=*(volatile f64*)0x800F56B8;
        color[3]=(f64)alpha>=boundary?((u32)frontend_trunc_word((f64)alpha-boundary)^0x80000000):(u32)frontend_trunc_word((f64)alpha);
    }
    f32 *position=(f32*)(player+0xB2F4);
    f32 point[3]={position[0]+*(f32*)(bar+0x614),position[1]+*(f32*)(bar+0x618),position[2]+*(f32*)(bar+0x61C)},projected[3];
    game=frontend_current_game();((void (*)(void*,void*,void*))0x80003918)(projected,game+0x270,point);
    f32 y=projected[1]-*(volatile f32*)0x800F56C8;y=y / *(volatile f32*)0x800F56CC;
    f32 x=projected[0]-*(volatile f32*)0x800F56C0;x=x / *(volatile f32*)0x800F56C4;
    f32 width=*(volatile f32*)0x800F56D0,end_y=y+*(volatile f32*)0x800F56D4;
    game=frontend_current_game();
    ((void (*)(void*,u32,void*,f32,f32,f32,f32))0x800B44EC)(game+0x210,*(u32*)(p+0x6B8),color,x,y,x+width,end_y);
    u8 region[16];*(u32*)region=(u32)(frontend_current_game()+0x210);
    *(u16*)(region+4)=*(u16*)(p+0x6BE);*(u16*)(region+6)=0;*(u16*)(region+8)=0;*(u16*)(region+12)=7;
    f32 scaled=*(f32*)state * *(volatile f32*)0x800F56D8;scaled=scaled / *(volatile f32*)0x800F56DC;
    *(u16*)(region+10)=(u16)((u32)frontend_trunc_word((f64)scaled)+2);
    scaled=*(f32*)state * *(volatile f32*)0x800F56D8;scaled=scaled / *(volatile f32*)0x800F56DC;
    scaled=scaled+*(volatile f32*)0x800F56E0;scaled=scaled*width;scaled=scaled / *(volatile f32*)0x800F56E4;
    f32 end_x=x+scaled;
    ((void (*)(void*,void*,f32,f32,f32,f32))0x800B42EC)(region,color,x,y,end_x,end_y);
    u32 pixels=*(u16*)(region+10);
    if((u32)(pixels-30)<=29){
        if(bar[0x610]<=19){
            *(u16*)(region+4)=*(u16*)(p+0x6C2);*(u16*)(region+10)=31;
            ((void (*)(void*,void*,f32,f32,f32,f32))0x800B42EC)(region,color,x,y,x+*(volatile f32*)0x800F56E8,end_y);
        }
    }else if(pixels>59 && bar[0x610]<=19){
        *(u16*)(region+4)=*(u16*)(p+0x6C2);
        ((void (*)(void*,void*,f32,f32,f32,f32))0x800B42EC)(region,color,x,y,end_x,end_y);
    }
}

static void frontend_team_rect(f32 *out,u32 address,u32 team) {
    for(u32 i=0;i<6;++i){((u32*)out)[i]=((volatile u32*)address)[i];}
    f32 shift=*(volatile f32*)0x80182F58*(f32)team;
    f32 x=*(volatile f32*)0x80182F5C+out[0];out[0]=x+shift;
    x=*(volatile f32*)0x80182F5C+out[1];out[1]=x+shift;
    out[2]=out[2]+*(volatile f32*)0x80182F60;out[3]=out[3]+*(volatile f32*)0x80182F60;
}
extern "C" void func_8006160C(void *self,u32 player_index) {
    u8 *p=(u8*)self,*game=frontend_current_game(),*player=game+0x520+player_index*0xB400;
    u32 layout=*(volatile u8*)0x801A5C98;
    f32 head[6],background[6];
    frontend_team_rect(head,0x80182E08+layout*0xA8,player[0xB385]);
    frontend_team_rect(background,0x80182E38+layout*0xA8,player[0xB385]);
    u32 scratch[4];((void (*)(void*,u32,u32))0x80082874)(scratch,0,16);
    scratch[0]=127;scratch[1]=127;scratch[2]=127;scratch[3]=((u32*)(p+0x98C))[player[0xB385]+3];
    u32 color[4]={scratch[0],scratch[1],scratch[2],scratch[3]};game=frontend_current_game();
    ((void (*)(void*,u32,void*,f32,f32,f32,f32))0x800B44EC)(game+0x210,((u32*)(p+0x6AC))[player[0xB386]+13],color,background[0],background[2],background[1],background[3]);
    for(u32 i=0;i<4;++i){
        f32 shift=((f32 (*)(u32,u32))0x8005EFF0)(player[0xB383],i<2?0:1);head[i]=head[i]+shift;
    }
    u32 expression=0;
    if(*(u32*)(player+0x87D8)!=0){expression=1;}
    else{f32 change=*(f32*)(player+0x87E0)-*(f32*)(player+0x87E8);if((f64)change<*(volatile f64*)0x800F5680){expression=2;}}
    game=frontend_current_game();
    ((void (*)(void*,u32,void*,f32,f32,f32,f32))0x800B44EC)(game+0x210,((u32*)(p+0x720))[player_index*3+expression],color,head[0],head[2],head[1],head[3]);
    for(u32 i=0;i<4;++i){scratch[i]=((volatile u32*)(0x80182DC8+player[0xB386]*16))[i];}scratch[3]=color[3];
    f32 overlay[6];layout=*(volatile u8*)0x801A5C98;
    frontend_team_rect(overlay,0x80182E98+layout*0xA8,player[0xB385]);game=frontend_current_game();
    ((void (*)(void*,u32,void*,f32,f32,f32,f32))0x800B44EC)(game+0x210,((u32*)(p+0x6AC))[player[0xB385]+25],scratch,overlay[0],overlay[2],overlay[1],overlay[3]);
}

static void frontend_health_bar(void *self,u32 player_index,bool secondary) {
    u8 *p=(u8*)self;
    if(secondary && *(u32*)(*(u8**)(frontend_current_game()+0x518)+0x5CC)==0){return;}
    u32 color[4];for(u32 i=0;i<4;++i){color[i]=((volatile u32*)0x800F5800)[i];}
    u32 layout=*(volatile u8*)0x801A5C9C;
    volatile f32 *base=(volatile f32*)(0x80182F78+layout*0xD8+(secondary?0x18:0));
    volatile f32 *target=(volatile f32*)(0x80182F78+layout*0xD8+(secondary?0:0x18));f32 rect[6];
    u8 *state=*(u8**)(p+(secondary?0x9FC:0x9EC)+player_index*4)+0x87BC;
    if(((u32*)(p+0x9D8))[player_index]!=0){
        u32 age=p[0x9E8+player_index];
        for(u32 i=2;i<4;++i){
            if(age<=29){f32 change=target[i]-base[i];change=change*(f32)age;
                change=change / *(volatile f32*)(secondary?0x800F5858:0x800F5830);rect[i]=base[i]+change;}
            else{rect[i]=target[i];}
        }
        if(age>=10 && age<=21){color[3]=63+((secondary?age-9:22-age)*63)/13;}
        else if(secondary){color[3]=age<=7?63:127;}else if(age>21){color[3]=63;}
        for(u32 i=0;i<6;++i){
            if(i==2 || i==3){continue;}
            if(age<=21){f32 change=target[i]-base[i];change=change*(f32)age;
                change=change / *(volatile f32*)(secondary?0x800F585C:0x800F5834);rect[i]=base[i]+change;}
            else{rect[i]=target[i];}
        }
    }else{
        for(u32 i=0;i<6;++i){((u32*)rect)[i]=((volatile u32*)base)[i];}
        if(secondary){color[3]=63;}
    }
    f32 norm=*(volatile f32*)(secondary?0x800F5860:0x800F5838);
    f32 alpha=(f32)color[3]/norm,fade=(f32)((u32*)(p+0x98C))[player_index]/norm;
    alpha=alpha*fade;alpha=alpha*norm;
    f64 boundary=*(volatile f64*)(secondary?0x800F5868:0x800F5840);
    color[3]=(f64)alpha>=boundary?((u32)frontend_trunc_word((f64)alpha-boundary)^0x80000000):(u32)frontend_trunc_word((f64)alpha);
    f32 one=*(volatile f32*)(secondary?0x800F5870:0x800F5848);
    if(player_index==1){rect[0]=one-rect[0];rect[1]=one-rect[1];}
    u8 *game=frontend_current_game();u32 background=((u32 (*)(void*,u32))0x800B6C24)(game+0x240,0x800F5810);
    game=frontend_current_game();
    ((void (*)(void*,u32,void*,f32,f32,f32,f32))0x800B44EC)(game+0x240,background,color,rect[0],rect[2],rect[1],rect[3]);
    if(player_index==1){rect[0]=one-rect[0];rect[1]=one-rect[1];}
    f32 percent=*(volatile f32*)(secondary?0x800F5874:0x800F584C);
    for(u32 pass=0;pass<2;++pass){
        f32 health=*(f32*)(state+(pass==0?0x2C:0x24));f32 width=health*rect[5];width=width/percent;
        f32 offset=rect[0]+rect[4];rect[1]=offset+width;
        if(player_index==1){rect[0]=one-rect[0];rect[1]=one-rect[1];}
        game=frontend_current_game();u16 texture=(u16)((u32 (*)(void*,u32))0x800B6C24)(game+0x240,pass==0?0x800F5818:0x800F5820);
        u8 image[16];*(u32*)image=(u32)(frontend_current_game()+0x240);*(u16*)(image+4)=texture;
        *(u16*)(image+6)=0;*(u16*)(image+8)=0;*(u16*)(image+12)=31;
        s32 integer=frontend_trunc_word((f64)*(f32*)(state+(pass==0?0x2C:0x24)));
        s32 scaled=(s32)((u32)integer*148u);*(u16*)(image+10)=(u16)(scaled/100+93);
        ((void (*)(void*,void*,f32,f32,f32,f32))0x800B42EC)(image,color,rect[0],rect[2],rect[1],rect[3]);
        if(pass==0 && player_index==1){rect[0]=one-rect[0];rect[1]=one-rect[1];}
    }
}
extern "C" void RenderHealthBar1__4COSDUc(void *self,u32 player_index) {frontend_health_bar(self,player_index,false);}
extern "C" void RenderHealthBar2__4COSDUc(void *self,u32 player_index) {frontend_health_bar(self,player_index,true);}

static bool frontend_pause_key(void *self,u32 key) {return ((s32 (*)(void*,u32))0x80063548)(self,key)!=0;}
static void frontend_pause_sound(u32 sound) {
    u32 temporary[2];((void (*)(void*,void*,u32))0x8007B844)(temporary,*(void**)(frontend_current_game()+0x2D894),sound);
    ((void (*)(void*))0x8007C2F0)(temporary);
}
static void frontend_restore_audio() {
    ((void (*)(void*,f32,f32))0x8007AD0C)(*(void**)(frontend_current_game()+0x2D894),*(volatile f32*)0x801A5C0C,*(volatile f32*)0x801A5C08);
}
static void frontend_resume_event(u8 *p) {
    ((void (*)(void*,u32))0x80006650)(*(void**)(frontend_current_game()+0x4FC),0);
    p[0xA18]=p[0xA19];
    ((void (*)(void*,u32,u32,u32,u32))0x800036E8)(*(void**)(frontend_current_game()+0x2D884),0x108,0,0,1);
}
extern "C" void func_80062A44(void *self) {
    u8 *p=(u8*)self;
    if(frontend_pause_key(self,15)){
        frontend_pause_sound(6);
        ((void (*)(void*,u32))0x80006650)(*(void**)(frontend_current_game()+0x4FC),0);
        p[0xA18]=p[0xA19];frontend_restore_audio();
        ((void (*)(void*,u32,u32,u32,u32))0x800036E8)(*(void**)(frontend_current_game()+0x2D884),0x108,0,0,1);
        *(u32*)(p+0x28)=0;return;
    }
    if(frontend_pause_key(self,5) && p[0x77E]!=0 && (*(u32*)(p+0x77C)&0xFF00FF00)!=0x02000100){
        p[0x77E]=(u8)(p[0x77E]-1);p[0x20]=2;frontend_pause_sound(7);
    }else if(frontend_pause_key(self,6) && p[0x77E]!=(s32)p[0x77D]-1){
        p[0x77E]=(u8)(p[0x77E]+1);p[0x20]=2;frontend_pause_sound(7);
    }
    bool leave=false;
    if(frontend_pause_key(self,1) || frontend_pause_key(self,4) || frontend_pause_key(self,3)){
        u32 mode=p[0x77C];
        if(mode==0){
            if(frontend_pause_key(self,1)){
                u32 selected=p[0x77E];
                if(selected==0){frontend_resume_event(p);frontend_pause_sound(8);}
                else if(selected==1 || selected==2){frontend_pause_sound(8);((void (*)(void*,u32))0x80063178)(self,selected);}
            }
        }else if(mode==1){
            u32 selected=p[0x77E];
            if(selected==0 || selected==1){
                frontend_pause_sound(8);
                u8 *audio=*(u8**)(frontend_current_game()+0x2D894);u32 offset=selected==0?0x9B4:0x9B0;
                *(f32*)(p+offset)=*(f32*)(audio+(selected==0?4:0)) * *(volatile f32*)0x800F5774;
                if(frontend_pause_key(self,1) || frontend_pause_key(self,4)){*(f32*)(p+offset)=*(f32*)(p+offset)+*(volatile f32*)0x800F5778;}
                else if(frontend_pause_key(self,3)){*(f32*)(p+offset)=*(f32*)(p+offset)-*(volatile f32*)0x800F5778;}
                f32 value=*(f32*)(p+offset);
                if(value>*(volatile f32*)0x800F577C){*(f32*)(p+offset)=*(volatile f32*)0x800F5780;}
                else if(value<*(volatile f32*)0x800F5784){*(f32*)(p+offset)=*(volatile f32*)0x800F5774;}
                else if(value<*(volatile f32*)0x800F5780){*(f32*)(p+offset)=*(volatile f32*)0x800F5780;}
                u32 text=((u32 (*)(u32))0x8000FFD4)(selected==0?0x99:0x9A);
                ((void (*)(void*,u32,...))0x800825F8)(p+(selected==0?0x77F:0x798),0x800F576C,text,(f64)*(f32*)(p+offset));
                f32 level=*(f32*)(p+offset) / *(volatile f32*)0x800F5774;
                audio=*(u8**)(frontend_current_game()+0x2D894);
                if(selected==0){((void (*)(void*,f32,f32))0x8007AD0C)(audio,level,*(f32*)audio);}
                else{((void (*)(void*,f32,f32))0x8007AD0C)(audio,*(f32*)(audio+4),level);}
            }else if(selected==2 && frontend_pause_key(self,1)){
                frontend_pause_sound(8);leave=true;
                *(volatile f32*)0x801A5C0C=*(f32*)(p+0x9B4) / *(volatile f32*)0x800F5774;
                *(volatile f32*)0x801A5C08=*(f32*)(p+0x9B0) / *(volatile f32*)0x800F5774;
            }
        }else if(mode==2 && frontend_pause_key(self,1)){
            u32 selected=p[0x77E];
            if(selected==0){p[0x77E]=2;}
            else if(selected==1){
                ((void (*)(void*,u32))0x80006650)(*(void**)(frontend_current_game()+0x4FC),0);
                ((void (*)(void*,u32,u32,u32))0x80003604)(*(void**)(frontend_current_game()+0x2D884),0x102,0,0);
            }else if(selected==2){leave=true;}
        }
    }
    if(frontend_pause_key(self,2) || leave){
        if(p[0x77C]==1){frontend_restore_audio();}
        if(p[0x77C]==1 || p[0x77C]==2){frontend_pause_sound(6);((void (*)(void*,u32))0x80063178)(self,0);}
    }
}

extern "C" void RenderStaticOSDParts__4COSDUc(void *self,u32 player_index) {
    u8 *p=(u8*)self;u32 layout=*(volatile u8*)0x801A5C9C;f32 rect[6];
    for(u32 i=0;i<6;++i){((u32*)rect)[i]=((volatile u32*)(0x80182FA8+layout*0xD8))[i];}
    f32 one=*(volatile f32*)0x800F57CC;
    if(player_index==1){rect[0]=one-rect[0];rect[1]=one-rect[1];}
    u32 scratch[4];((void (*)(void*,u32,u32))0x80082874)(scratch,0,16);
    scratch[0]=127;scratch[1]=127;scratch[2]=127;scratch[3]=((u32*)(p+0x98C))[player_index];
    u32 color[4]={scratch[0],scratch[1],scratch[2],scratch[3]};
    u8 *state=*(u8**)(p+0x9EC+player_index*4)+0x87BC,*game=frontend_current_game();
    u32 texture=((u32 (*)(void*,u32))0x800B6C24)(game+0x240,0x800F57BC);
    f32 angle=*(f32*)(p+0x664+player_index*0x14) / *(volatile f32*)0x800F57D0;
    angle=angle * *(volatile f32*)0x800F57D4;f32 sine=((f32 (*)(f32))0x800814EC)(angle);
    angle=*(f32*)(p+0x664+player_index*0x14) / *(volatile f32*)0x800F57D0;
    angle=angle * *(volatile f32*)0x800F57D4;f32 cosine=((f32 (*)(f32))0x800813EC)(angle);
    f32 twice=rect[1]+rect[1],center_x=rect[0]+twice;center_x=center_x / *(volatile f32*)0x800F57D8;
    f32 center_y=rect[2]+rect[3];center_y=center_y * *(volatile f32*)0x800F57DC;
    ((void (*)(f32,f32,f32,f32))0x800B41FC)(sine,cosine,center_x,center_y);
    game=frontend_current_game();
    ((void (*)(void*,u32,void*,f32,f32,f32,f32))0x800B44EC)(game+0x240,texture,color,rect[0],rect[2],rect[1],rect[3]);
    f32 fraction;
    if(*(u32*)(state+0x1C)!=0){
        f32 denominator=(f32)*(volatile u32*)0x800FC960 * *(volatile f32*)0x800F57F0;
        fraction=(f32)*(s16*)(state+0x20)/denominator;
    }else{fraction=*(f32*)(state+0x18) / *(volatile f32*)0x800F57F4;}
    bool draw=true;
    if(*(u32*)(state+0x1C)==0 && *(f32*)(state+0x18)==*(volatile f32*)0x800F57F4 && p[0x2C]<=17){draw=false;}
    if(draw){
        if(player_index==1){rect[0]=one-rect[0];rect[1]=one-rect[1];}
        f32 start=rect[0]+rect[4];rect[1]=frontend_fmadds(rect[5],fraction,start);
        if(player_index==1){rect[1]=one-rect[1];rect[0]=one-rect[0];}
        game=frontend_current_game();u16 fill=(u16)((u32 (*)(void*,u32))0x800B6C24)(game+0x240,0x800F57C4);
        u8 image[16];*(u32*)image=(u32)(frontend_current_game()+0x240);*(u16*)(image+4)=fill;
        *(u16*)(image+6)=0;*(u16*)(image+8)=0;*(u16*)(image+12)=31;
        f32 scaled=fraction * *(volatile f32*)0x800F57F8;
        *(u16*)(image+10)=(u16)((u32)frontend_trunc_word((f64)scaled)+100);
        ((void (*)(f32,f32,f32,f32))0x800B41FC)(sine,cosine,center_x,center_y);
        ((void (*)(void*,u32,f32,f32,f32,f32))0x800B42EC)(image,0,rect[0],rect[2],rect[1],rect[3]);
    }
    f32 identity=*(volatile f32*)0x800F57FC;
    ((void (*)(f32,f32,f32,f32))0x800B41FC)(identity,identity,identity,identity);
    layout=*(volatile u8*)0x801A5C9C;f32 stars[6];
    for(u32 i=0;i<6;++i){((u32*)stars)[i]=((volatile u32*)(0x80183008+layout*0xD8))[i];}
    if(player_index==1){stars[0]=one-stars[0];stars[1]=one-stars[1];}
    for(u32 i=0;i<frontend_current_game()[0x2C4+player_index];++i){
        u32 phase=(i*2+p[0x2C]/6)%6+1;
        u32 slot=phase==1?0:(phase==2 || phase==6?1:(phase==3 || phase==5?2:3));
        game=frontend_current_game();u32 material=((u32*)(p+0x6D0))[slot];
        ((void (*)(void*,u32,void*,f32,f32,f32,f32))0x800B44EC)(game+0x210,material,color,stars[phase<=4?0:1],stars[2],stars[phase<=4?1:0],stars[3]);
        if(player_index==0){stars[0]=stars[0]+stars[4];stars[1]=stars[1]+stars[4];}
        else{stars[0]=stars[0]-stars[4];stars[1]=stars[1]-stars[4];}
    }
}

static u8 *frontend_make_screen(u32 size,u32 vtable) {
    u8 *object=(u8*)((void *(*)(u32))0x800C6F38)(size);
    func_80013F80(object);*(u32*)(object+0x1C)=vtable;return object;
}
static void frontend_child(u8 *object,u32 offset,u32 constructor) {((void (*)(void*))constructor)(object+offset);}
static u8 *frontend_build_screen(u32 index) {
    static const u32 sizes[22]={0xB40,0x5C8,0x1C8,0xE8,0x59C,0x46D4,0x6B8,0x598,0x3E8,0x358,0xAA4,0x6458,0x358,0xA38,0x36A8,0x46D4,0x3F4,0x540,0x538,0x2F4,0x110,0x1C0};
    static const u32 external[22]={0,0x80019CA8,0,0,0x80016BA8,0x800E3370,0,0,0,0,0,0x800E2FA0,0,0,0x800E2E7C,0x800E3200,0,0x800184DC,0x8001BC08,0,0,0};
    static const u32 vtables[22]={0x80190D48,0,0x80190DB0,0x80190C10,0,0,0x80191158,0x801910F0,0x80191088,0x80191020,0x801911C0,0,0x80191360,0x801913C8,0,0,0x80190E18,0,0,0x80190BA8,0x801912F8,0x80190C78};
    if(external[index]!=0){void *memory=((void *(*)(u32))0x800C6F38)(sizes[index]);return (u8*)((void *(*)(void*))external[index])(memory);}
    u8 *object=frontend_make_screen(sizes[index],vtables[index]);
    if(index==0){
        for(u32 i=0;i<6;++i){frontend_child(object,0x30+i*0xA0,0x80010684);}
        frontend_child(object,0x3F0,0x800112E4);frontend_child(object,0x57C,0x80010F4C);
    }else if(index==2){for(u32 i=0;i<3;++i){frontend_child(object,0x24+i*0x8C,0x80010784);}}
    else if(index==3){for(u32 i=0;i<4;++i){frontend_child(object,0x24+i*0x2C,0x8001009C);}}
    else if(index>=6 && index<=9){
        frontend_child(object,0x20,0x80010784);u32 count=index==6?8:(index==7?6:(index==8?3:2));
        for(u32 i=0;i<count;++i){frontend_child(object,0xAC+i*0x90,0x80010E88);}
        frontend_child(object,0xAC+count*0x90,0x800112E4);
    }else if(index==10){frontend_child(object,0x20,0x800123B4);frontend_child(object,0x910,0x800112E4);}
    else if(index==12){
        frontend_child(object,0x20,0x80010E88);frontend_child(object,0xB0,0x80010E88);
        frontend_child(object,0x140,0x80010784);frontend_child(object,0x1CC,0x800112E4);
    }else if(index==13){
        for(u32 i=0;i<3;++i){frontend_child(object,0x28+i*0x8C,0x80010784);}
        for(u32 i=0;i<4;++i){frontend_child(object,0x1CC+i*0x8C,0x80010784);}
        for(u32 i=0;i<4;++i){frontend_child(object,0x3FC+i*0x8C,0x80010784);}
        for(u32 i=0;i<4;++i){frontend_child(object,0x62C+i*0xA0,0x80010684);}
        frontend_child(object,0x8AC,0x800112E4);
    }else if(index==16){
        frontend_child(object,0x20,0x80010784);frontend_child(object,0xAC,0x80012B58);frontend_child(object,0x260,0x800112E4);
    }else if(index==19){
        frontend_child(object,0x20,0x80010E88);frontend_child(object,0xB0,0x80010E88);frontend_child(object,0x140,0x800112E4);
    }else if(index==20){frontend_child(object,0x20,0x80010784);}
    else if(index==21){frontend_child(object,0x20,0x800112E4);}
    return object;
}
extern "C" void Initialise__9CFrontEndUcUc(void *self,u32 entry,u32 unused) {
    (void)unused;u8 *p=(u8*)self;
    ((void (*)(void*,u32))0x80015944)(*(void**)(frontend_current_game()+0x518),*(volatile u32*)0x801A5BFC!=0?3:1);
    if(entry==2 || *(u32*)(*(u8**)(frontend_current_game()+0x518)+0x5D0)!=0){
        for(u32 i=0;i<22;++i){((u32*)(p+4))[i]=0;}
        ((u8**)(p+4))[16]=frontend_build_screen(16);frontend_screen_call(p,16,0x10);frontend_screen_call(p,16,0x18);
        if(entry!=2){
            ((u8**)(p+4))[17]=frontend_build_screen(17);frontend_screen_call(p,17,0x10);frontend_screen_call(p,17,0x18);
            ((u8**)(p+4))[13]=frontend_build_screen(13);frontend_screen_call(p,13,0x10);frontend_screen_call(p,13,0x18);
        }
    }else{
        for(u32 i=0;i<22;++i){((u8**)(p+4))[i]=frontend_build_screen(i);}
        for(u32 i=0;i<22;++i){frontend_screen_call(p,i,0x10);frontend_screen_call(p,i,0x18);}
    }
    f32 zero[3];((void (*)(void*,u32,u32))0x80082874)(zero,0,12);
    f32 up[3],eye[3];for(u32 i=0;i<3;++i){((u32*)up)[i]=((volatile u32*)0x800F1544)[i];((u32*)eye)[i]=((volatile u32*)0x800F1550)[i];}
    ((void (*)(void*,void*,void*,void*))0x8002A090)(p+0x520,eye,zero,up);
    u32 mode=p[0x5BE],state=0xFFFFFFFF;
    if(mode==0){
        if((s32)entry>=0 && entry<=1){
            u8 *game=frontend_current_game();
            if(*(u32*)(game+0x2D8B8)!=0){*(u32*)(game+0x2D8B8)=0;*(u32*)p=17;*(u32*)(p+0x5E0)=4;}
            else{state=4;}
        }else if(entry==2){state=16;}
    }else if(mode==5){state=entry==0?4:2;}
    else if(mode==4){
        u8 *game=frontend_current_game();u32 special=*(u32*)(*(u8**)(game+0x518)+0x5D0);
        if(*(u32*)(game+0x2D8E4)!=0){*(u32*)(game+0x2D8E4)=0;*(u32*)p=17;*(u32*)(p+0x5E0)=special!=0?13:4;}
        else{state=special!=0?13:4;}
    }else if(mode!=6){state=4;}
    if(state!=0xFFFFFFFF){*(u32*)p=state;frontend_screen_call(p,state,0x30);}
}

static void frontend_results_event(u8 *p,u32 event,u32 first,u32 second) {
    ((void (*)(void*,u32,u32,u32))0x80003604)(*(void**)(frontend_current_game()+0x2D884),event,first,second);
    *(u32*)(p+0x9D0)=1;
}
static void frontend_results_text(u8 *p,u32 id,f32 x,f32 y) {
    u32 text=((u32 (*)(u32))0x8000FFD4)(id);
    ((void (*)(void*,u32,...))0x8000B91C)(p+0x10,text,(f64)x,(f64)y);
}
extern "C" void frontend_results_body(void *self,u32 *color) {
    u8 *p=(u8*)self;if(*(u32*)(p+0x9C4)==0){return;}
    if(*(u32*)(p+0x9BC)!=0){
        u32 remaining=*(u32*)(p+0x9B8);
        for(u32 i=0;i<4;++i){color[i]=((volatile u32*)0x800F5374)[i];}
        if(remaining==0){return;}
        u32 fps=*(volatile u32*)0x800FC960;
        if(remaining>fps*11){color[3]=(fps*12-remaining)*127/fps;}
        else if(remaining<fps){color[3]=remaining*127/fps;}
        *(u32*)(p+0x18)=(u32)color;
        f32 scale=*(volatile f32*)0x800F53AC;*(f32*)(p+0x14)=scale;
        frontend_results_text(p,0x93,*(volatile f32*)0x800F53B0,*(volatile f32*)0x800F53B4);
        *(f32*)(p+0x14)=*(volatile f32*)0x800F53B8;
        frontend_results_text(p,0x91,*(volatile f32*)0x800F53BC,*(volatile f32*)0x800F53C0);
        frontend_results_text(p,0x90,*(volatile f32*)0x800F53C4,*(volatile f32*)0x800F53C0);
        remaining=*(u32*)(p+0x9B8);fps=*(volatile u32*)0x800FC960;
        if(remaining%fps==0){
            u32 second=remaining/fps;
            if(second>=2 && second<=11){
                ((void (*)(void*,u32,u32,u32,u32,f32,f32))0x8005FB44)(self,0,0x800F5384+(11-second)*4,0,1,scale,*(volatile f32*)0x800F53C8);
            }
        }
        remaining=*(u32*)(p+0x9B8)-1;*(u32*)(p+0x9B8)=remaining;
        if(remaining==0 && *(u32*)(p+0x9D0)==0){frontend_results_event(p,0x102,0,0);}
        u32 controller=99;u8 *game=frontend_current_game();u32 count=game[0x2D874];
        for(u8 i=0;i<count;i=(u8)(i+1)){
            u8 *player=game+0x520+i*0xB400;
            if(player[0xB3EC]==0){controller=player[0xB384];break;}
        }
        if(((s32 (*)(void*,u32,u32))0x8000650C)(*(void**)(frontend_current_game()+0x4FC),0x12,controller)!=0){
            if(*(u32*)(p+0x9D0)==0){frontend_results_event(p,0x102,0,0);}return;
        }
        if(((s32 (*)(void*,u32,u32))0x8000655C)(*(void**)(frontend_current_game()+0x4FC),0x11,controller)!=0 && *(u32*)(p+0x9D0)==0){
            ((void (*)(void*,u32,u32,u32))0x80003604)(*(void**)(frontend_current_game()+0x2D884),0x402,1,0);
            game=frontend_current_game();game[0x2C9]=(u8)(game[0x2C9]-1);*(u32*)(p+0x9D0)=1;
        }
        return;
    }
    if(*(u32*)(p+0x9C0)!=0){
        u8 *game=frontend_current_game();u32 controller=game[0xB8A4];
        if(((s32 (*)(void*,u32,u32))0x8000655C)(*(void**)(game+0x4FC),0x13,controller)!=0 && *(u32*)(p+0x9D0)==0){frontend_results_event(p,0x102,0,0);}
        return;
    }
    u8 *game=frontend_current_game();bool special=*(u32*)(*(u8**)(game+0x518)+0x5D0)!=0;
    for(u32 i=0;i<4;++i){color[i]=((volatile u32*)0x800F5374)[i];}
    *(f32*)(p+0x14)=*(volatile f32*)0x800F53CC;*(u32*)(p+0x18)=(u32)color;
    if(special){frontend_results_text(p,0x91,*(volatile f32*)0x800F53B0,*(volatile f32*)0x800F53C0);}
    else{
        frontend_results_text(p,0x92,*(volatile f32*)0x800F53BC,*(volatile f32*)0x800F53C0);
        frontend_results_text(p,0x90,*(volatile f32*)0x800F53C4,*(volatile f32*)0x800F53C0);
    }
    for(u8 i=0;i<frontend_current_game()[0x2D874];i=(u8)(i+1)){
        game=frontend_current_game();u8 *player=game+0x520+i*0xB400;
        if(player[0xB3EC]!=0){continue;}
        u32 controller=player[0xB384];
        if(special){
            if(((s32 (*)(void*,u32,u32))0x8000650C)(*(void**)(game+0x4FC),0x11,controller)!=0){
                if(*(u32*)(p+0x9D0)==0){frontend_results_event(p,0x102,0,1);}return;
            }
        }else{
            if(((s32 (*)(void*,u32,u32))0x8000650C)(*(void**)(game+0x4FC),0x12,controller)!=0){
                if(*(u32*)(p+0x9D0)==0){frontend_results_event(p,0x102,0,0);}return;
            }
            if(((s32 (*)(void*,u32,u32))0x8000655C)(*(void**)(frontend_current_game()+0x4FC),0x11,controller)!=0){
                if(*(u32*)(p+0x9D0)==0){frontend_results_event(p,0x402,1,0);}return;
            }
        }
    }
    if(!special){
        u32 remaining=*(u32*)(p+0x9CC)-1;*(u32*)(p+0x9CC)=remaining;
        if(remaining==0){frontend_results_event(p,0x102,0,0);}
    }
}
// The original retains its local color address in self+0x18. Reserve the same
// caller-relative slot so that even this escaped pointer remains bit-identical;
// the full results logic above is ordinary C++, with its own separate frame.
extern "C" __attribute__((naked)) void func_8005E70C(void *self) {
    asm volatile("stwu 1,-56(1)\n\tmflr 0\n\tstw 0,60(1)\n\taddi 4,1,8\n\tbl frontend_results_body\n\tlwz 0,60(1)\n\tmtlr 0\n\taddi 1,1,56\n\tblr");
}

// PPC fctiwz's defined invalid-conversion word. This also preserves the
// original two-branch unsigned conversion for negative/out-of-range inputs.
static s32 frontend_trunc_word(f64 value) {
    if(!(value>=-2147483648.0 && value<2147483648.0)){return -2147483647-1;}
    return (s32)value;
}

extern "C" {
// 0x8007CB48, 104 bytes: scale master volume and submit its integer word.
void func_8007CB48(f32 volume) {
    f32 value=*(volatile f32*)0x801839CC*volume;
    f64 threshold=*(volatile f64*)0x800F6C58;
    u32 word;
    if((f64)value>=threshold){word=(u32)frontend_trunc_word((f64)value-threshold)^0x80000000;}
    else{word=(u32)frontend_trunc_word((f64)value);}
    ((void (*)(u32))0x800BF46C)(word);
}
// 0x8007CCF8, 104 bytes: frontend speaker mode -> driver mode mapping.
void func_8007CCF8(s32 mode) {
    *(volatile u32*)0x801839D4=(u32)mode;
    if(mode==0){((void (*)(u32))0x800BF44C)(0);}
    else if(mode==1){((void (*)(u32))0x800BF44C)(1);}
    else if(mode==2){((void (*)(u32))0x800BF44C)(3);}
}
// 0x8007CE98, 64 bytes: stop the driver voice and clear the live flags.
void func_8007CE98(void *context,void *instance) {
    (void)context;
    u8 *p=(u8*)instance;
    ((void (*)(u32,u32))0x800BE270)(*(u32*)(p+0x38),50);
    *(u32*)(p+0x34)=0;*(u32*)(p+0x48)=0;
}
// 0x8007BE70, 184 bytes: stop each linked event, unlink it, clear the list.
void func_8007BE70() {
    u8 *sentinel=*(u8 *volatile*)0x801AB9B4;
    u8 *node=*(u8**)(sentinel+8);
    while(node!=sentinel){
        u32 event=*(u32*)(node+0x14);
        if(event!=0){((void (*)(u32,u32))0x8007C584)(event,3);}
        node=(u8*)((void *(*)(void*))0x800AD818)(node);
    }
    if(*(volatile u32*)0x801AB9B8!=0){
        u8 *head=*(u8 *volatile*)0x801AB9B4;
        ((void (*)(u32,u32))0x800E4ECC)(0x801AB9B0,*(u32*)(head+4));
        head=*(u8 *volatile*)0x801AB9B4;*(u8**)(head+8)=head;
        head=*(u8 *volatile*)0x801AB9B4;*(u32*)(head+4)=0;
        head=*(u8 *volatile*)0x801AB9B4;*(u8**)(head+0xC)=head;
        *(volatile u32*)0x801AB9B8=0;
    }
}
// 0x8007C684, 152 bytes: construct a bank event if lookup succeeds.
void *func_8007C684(void *out,void *bank,void *description,u32 user) {
    u32 event=0;
    if(*(u32*)description!=0xFFFFFFFF &&
       ((s32 (*)(u32,u32*))0x8007C3A0)(*(u32*)bank,&event)!=0){
        ((void (*)(void*,void*,u32,void*,u32))0x8007C71C)(out,bank,event,description,user);
    }else{((u32*)out)[1]=0;((u32*)out)[0]=0;}
    return out;
}
// 0x8007C7E0, 176 bytes: update active records unless globally paused.
void func_8007C7E0(void *self,f32 delta) {
    if(*(volatile u32*)0x801839D0!=0){return;}
    u8 *range=*(u8**)self;
    u8 *end=*(u8**)(range+4);
    u8 *instance=*(u8**)range;
    while(instance!=end){
        if(*(u32*)(instance+0x48)!=0){
            s32 playing=func_8007CB14(instance);
            u32 flags=*(u32*)(instance+0x34);
            if(playing!=0){flags|=0x40000;}
            else{flags&=~0x40000u;}
            *(u32*)(instance+0x34)=flags;
            ((void (*)(void*,f32))0x8007C190)(instance,delta);
            ((void (*)(void*,void*))0x8007CED8)(self,instance);
        }
        instance+=0x4C;
    }
}
}

