typedef unsigned int u32;
extern "C" void __OSMaskInterrupts(u32 mask);
extern "C" void __OSSetInterruptHandler(int irq, void *handler);
extern "C" int func_80090524(int channel, int device, u32 *out);
extern "C" void func_80090A60(int channel, int device);
extern "C" int func_8008F6E4(int channel);
extern "C" void OSRegisterVersion(const char *version);

extern "C" __attribute__((section(".text.EXIInit"))) void EXIInit(void) {
    volatile u32 *regs = (volatile u32 *)0xCC006800;
    while ((regs[3] & 1u) != 0 || (regs[8] & 1u) != 0 || (regs[13] & 1u) != 0) {}
    __OSMaskInterrupts(0x007F8000u);
    regs[0] = 0;
    regs[5] = 0;
    regs[10] = 0;
    regs[0] = 0x2000;

    const u32 handlers[3] = {0x8008FD90u, 0x8008FE58u, 0x80090070u};
    for (int i = 0; i < 8; ++i)
        __OSSetInterruptHandler(9 + i, (void *)handlers[i % 3]);

    func_80090524(0, 2, (u32 *)0x80259A68);
    if (*(volatile u32 *)0x802599D0 != 0) {
        *(volatile u32 *)0x800030C4 = 0;
        *(volatile u32 *)0x800030C0 = 0;
        *(volatile u32 *)0x801EE180 = 0;
        *(volatile u32 *)0x801EE140 = 0;
        func_8008F6E4(0);
        func_8008F6E4(1);
    } else {
        u32 probe = 0;
        if (func_80090524(0, 0, &probe) != 0 && probe == 0x07010000u) {
            func_80090A60(1, 0);
        } else if (func_80090524(1, 0, &probe) != 0 && probe == 0x07010000u) {
            func_80090A60(0, 2);
        }
    }
    OSRegisterVersion(*(const char * volatile *)0x80259500);
}
