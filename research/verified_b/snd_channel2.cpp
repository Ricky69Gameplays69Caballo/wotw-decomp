// Sound channel setters on the active voice list (0x80254B78, count 0x80259F3C; handle -1 applies to every voice's
// channel, +0xC). 0x800BEE84 sets a channel's pitch (+0xD8) and recomputes it (0x800BEAA8); 0x800BEF14 sets its
// volume (+0x11C) and pushes volume times each voice's mix level (+0x120, voices +0x2C, count +0x6C) to the voices
// (0x800C5634).
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define F(a) (*(volatile float *)(uint32_t)(a))
#define VOICES 0x80254B78u
#define COUNT W(0x802613A0u - 0x7464)

extern "C" {
uint32_t func_800BF4F8(uint32_t handle);                        // channel lookup
void func_800BEAA8(uint32_t ch);
void func_800C5634(uint32_t voice, float volume);
}

extern "C" void func_800BEE84(uint32_t handle, float pitch) {
    uint32_t ch = func_800BF4F8(handle);
    if (handle == 0xFFFFFFFF) {
        for (uint32_t i = 0; i < COUNT; i++)
            func_800BEE84(W(W(VOICES + i * 4) + 0xC), pitch);
        return;
    }
    if (ch == 0)
        return;
    F(ch + 0xD8) = pitch;
    func_800BEAA8(ch);
}

extern "C" void func_800BEF14(uint32_t handle, float volume) {
    uint32_t ch = func_800BF4F8(handle);
    if (handle == 0xFFFFFFFF) {
        for (uint32_t i = 0; i < COUNT; i++)
            func_800BEF14(W(W(VOICES + i * 4) + 0xC), volume);
        return;
    }
    if (ch == 0)
        return;
    F(ch + 0x11C) = volume;
    for (uint8_t k = 0; k < W(ch + 0x6C); k++)
        func_800C5634(W(ch + 0x2C + k * 4), F(ch + 0x11C) * F(ch + 0x120 + k * 4));
}
