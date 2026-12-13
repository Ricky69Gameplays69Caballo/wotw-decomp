// PSR system init. 0x800B8304 allocates the four 12000-byte display buffers (0x8018882C..0x80188838) and the
// 24000-byte one (0x801F7BCC), then initialises the subsystems in order (0x800B4048, the GX FIFO setup 0x800BBEE4 on
// the three buffer descriptors at 0x801F7B0C / 0x801F7B4C / 0x801F7B8C, 0x800B9F74, capture texture, objects,
// 0x800BA478, 0x800B28F4, 0x800B5A90, 0x800B1950). 0x800B83E8 runs it, sets the render state block at 0x801F7A70
// (clear colour from 0x8018875C, depth range 0..1, flags) and clears 0x801F7A68, resets the GX state (0x800A8388),
// installs the draw-sync callback 0x800B9AA4 (previous one kept at 0x801F7A6C) and applies 0x80188804.
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define B(a) (*(volatile uint8_t *)(uint32_t)(a))
#define F(a) (*(volatile float *)(uint32_t)(a))

extern "C" {
void *func_800B9E80(uint32_t size, int align, int flags);        // PSR_Malloc
void func_800B4048(void);
void func_800BBEE4(void *a, void *b, void *c, void *buf, void *out);
void func_800B9F74(void);
void func_800B7FD0(void);
void func_800AECB0(void);
void func_800BA478(void);
void func_800B28F4(void);
void func_800B5A90(void);
void func_800B1950(void);
void func_800A8388(int a, int b);
void *func_800A5AF0(void *cb);                                  // GXSetDrawSyncCallback
void func_800A5F94(uint32_t v);
}

extern "C" void func_800B8304(void) {
    W(0x8018882Cu) = (uint32_t)func_800B9E80(0x2EE0, 0x20, 0);
    W(0x80188830u) = (uint32_t)func_800B9E80(0x2EE0, 0x20, 0);
    W(0x801F7BCCu) = (uint32_t)func_800B9E80(0x5DC0, 0x20, 0);
    W(0x80188834u) = (uint32_t)func_800B9E80(0x2EE0, 0x20, 0);
    W(0x80188838u) = (uint32_t)func_800B9E80(0x2EE0, 0x20, 0);
    func_800B4048();
    func_800BBEE4((void *)0x801F7B0Cu, (void *)0x801F7B4Cu, (void *)0x801F7B8Cu, (void *)W(0x801F7BCCu), (void *)0x80188810u);
    func_800B9F74();
    func_800B7FD0();
    func_800AECB0();
    func_800BA478();
    func_800B28F4();
    func_800B5A90();
    func_800B1950();
}

extern "C" void func_800B83E8(void) {
    func_800B8304();
    uint32_t st = 0x801F7A70u;
    uint8_t r = B(0x8018875Cu);
    float zero = F(0x800F8054u), one = F(0x800F8058u);
    uint8_t b = B(0x8018875Eu);
    uint8_t g = B(0x8018875Du);
    F(st + 0xC) = one;
    W(0x801F7A68u) = 0;
    W(st + 0x14) = 1;
    B(st + 0x18) = r;
    B(st + 0x19) = g;
    B(st + 0x1A) = b;
    F(st + 0) = zero;
    F(st + 4) = zero;
    W(st + 0x10) = 1;
    F(st + 8) = one;
    func_800A8388(0, 0);
    W(0x801F7A6Cu) = (uint32_t)func_800A5AF0((void *)0x800B9AA4u);
    func_800A5F94(W(0x80188804u));
}
