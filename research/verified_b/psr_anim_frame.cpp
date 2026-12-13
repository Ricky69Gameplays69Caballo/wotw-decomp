// PSR vertex animation (0x800AE6F4): for an animation (+0 model, +4 first frame, +0xC frame count, +0x1C frame
// data) on a scene whose model table (+8, 0x9C each; +0 model count) holds the model, copies the given frame's
// vertices (6 bytes each, header +0x28 vertices per frame) into the model's mesh blocks in order.
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))

extern "C" {
void func_800B1B00(uint32_t geometry, void *iter, int kind);
int func_800B1EC4(void *iter);
void *func_800827D0(void *dst, const void *src, uint32_t n);    // memcpy
}

extern "C" void func_800AE6F4(uint8_t *scene, uint8_t *anim, int frame) {
    uint32_t iter[0x11];
    volatile uint8_t *it = (volatile uint8_t *)iter;
    uint32_t model = W(anim);
    if (model >= W(scene))
        return;
    int f = frame - (int)W(anim + 4);
    if (f < 0 || f >= (int)W(anim + 0xC))
        return;
    uint32_t g = W(scene + 8) + model * 0x9C;
    uint8_t *src = (uint8_t *)(W(anim + 0x1C) + f * W(W(g) + 0x28) * 6);
    func_800B1B00(g, (void *)it, 1);
    while (func_800B1EC4((void *)it) != 0) {
        uint32_t bytes = *(volatile uint32_t *)(it + 0x1C) * 6;
        void *dst = (void *)*(volatile uint32_t *)(it + 0x20);
        uint8_t *s = src;
        src += bytes;
        func_800827D0(dst, s, bytes);
    }
}
