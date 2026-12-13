typedef unsigned int u32;
typedef unsigned short u16;
typedef unsigned char u8;
typedef float f32;

extern "C" void func_8000916C(void *);
extern "C" void func_800E481C(void *);
extern "C" void func_80047E2C(void *);
extern "C" void *func_800C6F38(u32);
extern "C" void *func_800062B0(void *);
extern "C" void *func_80007540(void *);
extern "C" void func_8001009C(void *);
extern "C" void *func_800144BC(void *);
extern "C" void *__5CFade(void *);
extern "C" void *func_8007A92C(void *);
extern "C" void *func_80055614(void *);
extern "C" void *func_8005F33C(void *);
extern "C" void *func_8000A074(void *);
extern "C" void __13CEventManager(void *);

extern "C" void func_800292E8(void *self) {
    u8 *base = (u8 *)self;
    func_8000916C(base + 0x500);

    for (u32 i = 0; i < 4; ++i)
        func_800E481C(base + 0x520 + i * 0xB400);
    for (u32 i = 0; i < 4; ++i)
        func_80047E2C(base + 0x2D520 + i * 0x38);

    *(u32 *)(base + 0x51C) = 0x801A5B48;

    void *p = func_800C6F38(0x1C);
    *(void **)(base + 0x4FC) = func_800062B0(p);

    p = func_800C6F38(1);
    *(void **)(base + 0x50C) = p;

    p = func_800C6F38(0xB0);
    *(void **)(base + 0x510) = func_80007540(p);

    p = func_800C6F38(0x2F8C);
    for (u32 i = 0; i < 6; ++i)
        func_8001009C((u8 *)p + 0x1B54 + i * 0x2C);
    for (u32 i = 0; i < 6; ++i)
        func_8001009C((u8 *)p + 0x2E84 + i * 0x2C);
    *(void **)(base + 0x514) = p;

    p = func_800C6F38(0x5E4);
    *(void **)(base + 0x518) = func_800144BC(p);

    p = func_800C6F38(0x20);
    *(void **)(base + 0x2D890) = __5CFade(p);

    p = func_800C6F38(0x78);
    *(void **)(base + 0x2D894) = func_8007A92C(p);

    p = func_800C6F38(0x334);
    *(void **)(base + 0x2D878) = p;
    f32 initial = *(volatile f32 *)0x800F26A8;
    *(f32 *)((u8 *)p + 0x2AC) = initial;
    *(f32 *)((u8 *)p + 0x2E8) = initial;
    *(f32 *)((u8 *)p + 0x2D4) = initial;
    *(f32 *)((u8 *)p + 0x2C0) = initial;

    p = func_800C6F38(0x599D4);
    for (u32 i = 0; i < 14; ++i) {
        *(u32 *)((u8 *)p + 0x180 + i * 0x1A0) = 0;
        *(u32 *)((u8 *)p + 0x184 + i * 0x1A0) = 0;
    }
    *(void **)(base + 0x2D87C) = p;
    *(u32 *)(base + 0x2D880) = 0;

    p = func_800C6F38(0x1BC);
    __13CEventManager(p);
    *(void **)(base + 0x2D884) = p;

    p = func_800C6F38(0xE8);
    *(void **)(base + 0x2D888) = func_80055614(p);

    p = func_800C6F38(0xA1C);
    *(void **)(base + 0x2D88C) = func_8005F33C(p);

    p = func_800C6F38(0xC);
    func_8000A074(p);
    *(u32 *)((u8 *)p + 8) = 0x801908C8;
    *(void **)(base + 0x2D898) = p;

    *(u32 *)(base + 0x2D8CC) = 1;
    *(u32 *)(base + 0x2D8B4) = 1;
    *(u32 *)(base + 0x2D89C) = 0;
    *(u32 *)(base + 0x2D8A0) = 0;
    *(u32 *)(base + 0x2D8A4) = 0;
    *(u32 *)(base + 0x2D8AC) = 0;
    *(u32 *)(base + 0x2D8B0) = 0;
    *(u32 *)(base + 0x2D8B8) = 0;
    *(u32 *)(base + 0x2D8BC) = 0;
    *(u32 *)(base + 0x2D8C0) = 0;
    *(u32 *)(base + 0x2D8C4) = 0;
    *(u32 *)(base + 0x2D8C8) = 0;
    *(u32 *)(base + 0x2D8D8) = 0;
    *(u32 *)(base + 0x2D8DC) = 0;
    *(u32 *)(base + 0x2D8E0) = 0;
}
