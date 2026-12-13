typedef unsigned int u32;
typedef unsigned char u8;
typedef unsigned short u16;
typedef signed short s16;
typedef float f32;
typedef void (*Fn0)(void *);
typedef void (*Fn2)(void *, void *);
typedef void (*Fn3)(void *, u32, u32);

extern "C" void func_80012B50(void *, u32);
extern "C" void func_80012434(void *);
extern "C" void func_800127E8(void *, f32, f32);
extern "C" void func_80010E74(void *, f32);
extern "C" void func_8001084C(void *, u32);
extern "C" void func_8001083C(void *, u32);
extern "C" void func_80011E6C(void *, u32);
extern "C" void func_80010700(void *, void *, void *);
extern "C" void func_8001034C(void *, f32, f32);
extern "C" void func_80011420(void *, u32, u32);

extern "C" void func_80028274(void *self) {
    u8 *b = (u8 *)self;
    func_80012B50(b + 0x20, 1);
    func_80012B50(b + 0x910, 1);
    func_80012434(b + 0x20);
    func_80012434(b + 0x910);

    f32 y0 = *(volatile f32 *)0x800F2644;
    f32 x0 = *(volatile f32 *)0x800F2648;
    f32 scale = *(volatile f32 *)0x800F264C;
    *(f32 *)(b + 0x5C) = y0;
    *(f32 *)(b + 0x60) = x0;
    func_800127E8(b + 0x20, scale, scale);
    f32 y1 = *(volatile f32 *)0x800F2650;
    *(f32 *)(b + 0x94C) = y1;
    *(f32 *)(b + 0x950) = x0;
    func_800127E8(b + 0x910, *(volatile f32 *)0x800F2654, scale);

    f32 lift = *(volatile f32 *)0x800F2658;
    *(f32 *)(b + 0x3304) = y0;
    *(f32 *)(b + 0x3308) = x0 - lift;
    func_80010E74(b + 0x32C8, *(volatile f32 *)0x800F265C);
    func_8001084C(b + 0x32C8, 1);
    *(u32 *)(b + 0x331C) = 1;
    *(u32 *)(b + 0x330C) = 1;
    *(f32 *)(b + 0x3390) = y1;
    *(f32 *)(b + 0x3394) = x0 - lift;
    func_80010E74(b + 0x3354, *(volatile f32 *)0x800F265C);
    func_8001084C(b + 0x3354, 1);
    func_8001083C(b + 0x3354, 0x72);
    *(u32 *)(b + 0x33A8) = 1;
    *(u32 *)(b + 0x3398) = 1;
    *(f32 *)(b + 0x341C) = *(volatile f32 *)0x800F2660;
    *(f32 *)(b + 0x3420) = *(volatile f32 *)0x800F2664;
    func_80010E74(b + 0x33E0, *(volatile f32 *)0x800F2668);
    func_8001084C(b + 0x33E0, 1);
    func_8001083C(b + 0x33E0, 0x107);
    *(u32 *)(b + 0x3434) = 1;
    func_80011E6C(b + 0x1200, 0);
    func_80011E6C(b + 0x1940, 1);

    f32 bias = *(volatile f32 *)0x800F266C;
    f32 offset = *(volatile f32 *)0x800F2670;
    f32 left = *(volatile f32 *)0x800F2674;
    f32 right = *(volatile f32 *)0x800F2678;
    *(f32 *)(b + 0x123C) = y0 + bias;
    *(f32 *)(b + 0x1240) = x0 + offset;
    *(f32 *)(b + 0x197C) = y1 - bias;
    *(f32 *)(b + 0x1980) = x0 + offset;
    for (u32 i = 0; i != 2; ++i) {
        u8 *p = b + 0x2088 + i * 0x2BC;
        *(u8 *)(p + 0x2B4) = (u8)i;
        *(f32 *)(p + 0x3C) = *(f32 *)(b + 0x5C + i * 0x8F0) - left;
        *(f32 *)(p + 0x40) = *(f32 *)(b + 0x60 + i * 0x8F0) + right;
    }

    u32 game = *(volatile u32 *)0x801A5B44;
    u8 *state = *(u8 **)(game + 0x518);
    func_80010700(b + 0x3608, (u8 *)(*(u32 *)(game + 0x518)) + 0x468, (void *)0x800F2634);
    *(f32 *)(b + 0x3644) = *(volatile f32 *)0x800F2660;
    *(f32 *)(b + 0x3648) = x0;
    f32 s = *(volatile f32 *)0x800F267C;
    func_8001034C(b + 0x367C, s, s);
    *(f32 *)(b + 0x263C) = y0;
    *(f32 *)(b + 0x2640) = x0;
    *(f32 *)(b + 0x277C) = y0;
    *(f32 *)(b + 0x2780) = x0;
    func_80010700(b + 0x2600, (u8 *)(*(u32 *)(game + 0x5B44 + 0x518)) + 0x468, (void *)0x800F263C);
    func_8001034C(b + 0x2674, s, s);
    *(f32 *)(b + 0x26E0) = x0;
    *(f32 *)(b + 0x2D44) = x0;
    *(f32 *)(b + 0x26DC) = y1;
    *(f32 *)(b + 0x2D40) = y1;
    func_80010700(b + 0x26A0, (u8 *)(*(u32 *)(game + 0x5B44 + 0x518)) + 0x468, (void *)0x800F263C);
    func_8001034C(b + 0x2714, s, s);
    func_80011420(b + 0x346C, 0x4A, 0x4B);
    *(u32 *)(b + 0x3600) = 0;
    *(u16 *)(b + 0x3604) = 3;
    *(u32 *)(b + 0x35F8) = *(volatile u32 *)(game + 0x514) + 0x10;
    *(f32 *)(b + 0x35FC) = *(volatile f32 *)0x800F2680;

    u8 *a = b + 0x20, *c = b + 0x1200, *d = b + 0x2088;
    for (u32 i = 0; i != 2; ++i, a += 0x8F0, c += 0x740, d += 0x2BC) {
        u8 *v = *(u8 **)(b + 0x1C);
        ((Fn2)*(u32 *)(v + 0x3C))(b + *(s16 *)(v + 0x38), a);
        v = *(u8 **)(b + 0x1C);
        ((Fn2)*(u32 *)(v + 0x3C))(b + *(s16 *)(v + 0x38), c);
        v = *(u8 **)(b + 0x1C);
        ((Fn2)*(u32 *)(v + 0x3C))(b + *(s16 *)(v + 0x38), d);
    }
#define DISPATCH(off, ptr) do { u8 *v = *(u8 **)(b + 0x1C); ((Fn2)*(u32 *)(v + 0x3C))(b + *(s16 *)(v + 0x38), (ptr)); } while (0)
    DISPATCH(0, b + 0x3608); DISPATCH(0, b + 0x2740); DISPATCH(0, b + 0x2600);
    DISPATCH(0, b + 0x2D04); DISPATCH(0, b + 0x26A0); DISPATCH(0, b + 0x32C8);
    DISPATCH(0, b + 0x3354); DISPATCH(0, b + 0x33E0); DISPATCH(0, b + 0x346C);
#undef DISPATCH
    u8 *v = *(u8 **)(b + 0x1C);
    ((Fn0)*(u32 *)(v + 0x34))(b + *(s16 *)(v + 0x30));
}

