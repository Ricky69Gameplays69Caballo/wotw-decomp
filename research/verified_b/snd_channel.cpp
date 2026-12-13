// Sound channel helpers on the active voice list (0x80254B78, count in the small-data word 0x80259F3C; each voice's
// +0xC is its channel handle, channels looked up with 0x800BF4F8). 0x800BE310 starts a channel fade to the given
// value (target / current +0x88 / +0x84, active flag +0x90) or, for handle -1, every valid voice's channel;
// 0x800BE3B8 stops a fade (jumping to the value unless the channel is idle, +0x80) or, for -1, all of them;
// 0x800BE468 says whether a handle names a channel; 0x800BE498 removes every voice that matches the key
// (0x800BE548), clearing its channel link and slot, releasing its sample's reference (+8, count +0x99) and moving
// the last voice into the gap.
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define B(a) (*(volatile uint8_t *)(uint32_t)(a))
#define VOICES 0x80254B78u
#define COUNT W(0x802613A0u - 0x7464)

extern "C" {
uint32_t func_800BF4F8(uint32_t handle);                        // channel lookup
int func_800BE548(uint32_t voice, uint32_t key);
int func_800BE468(uint32_t handle);
}

extern "C" void func_800BE310(uint32_t handle, uint32_t value) {
    uint32_t ch = func_800BF4F8(handle);
    if (ch == 0)
        return;
    if (handle == 0xFFFFFFFF) {
        for (uint32_t i = 0; i < COUNT; i++)
            if (func_800BE468(W(W(VOICES + i * 4) + 0xC)) != 0)
                func_800BE310(W(W(VOICES + i * 4) + 0xC), value);
        return;
    }
    W(ch + 0x88) = value;
    W(ch + 0x90) = 1;
    W(ch + 0x84) = value;
}

extern "C" void func_800BE3B8(uint32_t handle, uint32_t value) {
    uint32_t ch = func_800BF4F8(handle);
    if (ch == 0)
        return;
    if (handle == 0xFFFFFFFF) {
        for (uint32_t i = 0; i < COUNT; i++)
            func_800BE3B8(W(W(VOICES + i * 4) + 0xC), value);
        return;
    }
    if (W(ch + 0x80) == 0) {
        if (W(ch + 0x84) == 0xFFFFFFFF)
            return;
    } else {
        W(ch + 0x84) = value;
        W(ch + 0x88) = 0;
    }
    W(ch + 0x90) = 0;
}

extern "C" int func_800BE468(uint32_t handle) {
    return func_800BF4F8(handle) != 0 ? 1 : 0;
}

extern "C" void func_800BE498(uint32_t key) {
    for (uint32_t i = 0; i < COUNT; i++) {
        uint32_t v = W(VOICES + i * 4);
        if (func_800BE548(v, key) == 0)
            continue;
        W(W(v + 0xC)) = 0;
        W(v) = 0;
        uint32_t s = W(v + 8);
        B(s + 0x99) = B(s + 0x99) - 1;
        uint32_t n = COUNT - 1;
        COUNT = n;
        W(VOICES + i * 4) = W(VOICES + n * 4);
        i--;
    }
}
