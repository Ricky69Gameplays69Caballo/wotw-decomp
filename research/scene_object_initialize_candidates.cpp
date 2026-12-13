typedef unsigned int u32;
typedef unsigned char u8;
typedef unsigned short u16;
typedef signed short s16;
typedef float f32;
typedef void (*Method0)(void *);
typedef void (*Method2)(void *, void *, u32);

extern "C" void func_80014460(void *self);
extern "C" void func_8001083C(void *object, u32 id);
extern "C" void func_80012AD0(void *object, u32 value);
extern "C" void func_80012AC0(void *object, u8 value);
extern "C" void func_80011420(void *object, u32 first, u32 second);

extern "C" void func_80028078(void *self) {
    u8 *base = (u8 *)self;
    func_80014460(self);
    *(u32 *)(base + 0x18) = 1;

    // The object at +0x1C provides a signed this-adjustment and a virtual
    // method at +0x54 for each of the two setup callbacks.
    u8 *dispatch = *(u8 **)(base + 0x1C);
    s16 adjustment = *(s16 *)(dispatch + 0x50);
    Method2 setup = *(Method2 *)(dispatch + 0x54);
    setup(base + adjustment, base + 0x20, 0);
    dispatch = *(u8 **)(base + 0x1C);
    adjustment = *(s16 *)(dispatch + 0x50);
    setup = *(Method2 *)(dispatch + 0x54);
    setup(base + adjustment, base + 0x910, 1);

    func_8001083C(base + 0x32C8, 0x71);
    *(u32 *)(base + 0x330C) = 1;
    func_8001083C(base + 0x3354, 0x72);
    *(u32 *)(base + 0x3398) = 1;
    *(u32 *)(base + 0x3424) = 0;

    u32 game = *(volatile u32 *)0x801A5B44;
    u8 *gameState = *(u8 **)(game + 0x518);
    for (u32 i = 0; i < 2; ++i) {
        u8 *playerState = base + 0x20 + i * 0x8F0;
        u8 *subobject = base + 0x20F8 + i * 0x2BC;
        func_80012AD0(playerState, 0);
        *(u32 *)(subobject - 0x2C) = 0;
        gameState[0x564 + i * 0x17] = 0;

        u8 *object = *(u8 **)subobject;
        s16 offset = *(s16 *)(object + 0x20);
        Method0 method = *(Method0 *)(object + 0x24);
        method(base + 0x2088 + i * 0x2BC + offset);

        u8 input = gameState[0x56B + i * 0x17];
        func_80012AC0(playerState, input);

        object = *(u8 **)(base + 0x1270 + i * 0x740);
        offset = *(s16 *)(object + 0x20);
        method = *(Method0 *)(object + 0x24);
        method(base + 0x1200 + i * 0x740 + offset);
    }

    *(u32 *)(base + 0x2084) = 0;
    *(u32 *)(base + 0x64) = 0;
    *(u32 *)(base + 0x954) = 0;
    *(u32 *)(base + 0x2080) = 0;
    *(u32 *)(base + 0x2D48) = 1;
    *(u32 *)(base + 0x2644) = 1;
    *(u32 *)(base + 0x26E4) = 1;
    *(u32 *)(base + 0x2784) = 1;
    func_80011420(base + 0x346C, 0x4A, 0x4B);

    f32 firstBias = *(volatile f32 *)0x800F262C;
    f32 secondBias = *(volatile f32 *)0x800F2630;
    u32 reverse = *(volatile u32 *)0x801A5BF0;
    for (u32 i = 0; i < 2; ++i) {
        *(u32 *)(base + 0x1244 + i * 0x740) = 0;
        f32 value = reverse
            ? *(f32 *)(base + 0x1240 + i * 0x740) + firstBias
            : *(f32 *)(base + 0x60 + i * 0x8F0) + secondBias;
        *(f32 *)(base + 0x20C8 + i * 0x2BC) = value;
    }
}
