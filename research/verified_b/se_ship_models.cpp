// Ship special event model helpers. 0x80074404 lowers the three sail models (+0x93A3..+0x93A5) back down: for each
// one with a pending lift (+0x93A6 halfwords; with the flag only those lifted the full 0x1000) every vertex of every
// mesh block has half the lift taken off its height, and the lift is cleared. 0x800747F4 shuts the event down:
// stops both camera effects (+0x9374 / +0x9375), releases every active player (func_8003BBE0) and clears his hold
// flag, and resets the three sails' run flags, the hit flag and the countdown.
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define H(a) (*(volatile uint16_t *)(uint32_t)(a))
#define B(a) (*(volatile uint8_t *)(uint32_t)(a))
#define MGR W(0x801A5B44u)
#define NONE 0xC7

extern "C" {
void func_800B1B00(uint32_t geometry, void *iter, int kind);
int func_800B1EC4(void *iter);
void func_8002B37C(uint32_t camera, int effect);
void func_8003BBE0(uint32_t player);
}

extern "C" void func_80074404(uint8_t *self, int lifted_only) {
    uint32_t iter[0x11];
    volatile uint8_t *it = (volatile uint8_t *)iter;
    if (lifted_only != 0) {
        for (uint8_t i = 0; i != 3;) {
            uint32_t g = W(MGR + 0x1E8) + B(self + 0x93A3 + i) * 0x9C;
            uint32_t h = i * 2;
            i++;
            if (H(self + 0x93A6 + h) != 0x1000)
                continue;
            func_800B1B00(g, (void *)it, 4);
            while (func_800B1EC4((void *)it) != 0) {
                uint32_t n = *(volatile uint32_t *)(it + 0x34);
                uint32_t v = *(volatile uint32_t *)(it + 0x38);
                for (uint16_t j = 0; j < n; j++, v += 4)
                    H(v + 2) = H(v + 2) - (H(self + 0x93A6 + h) >> 1);
            }
            H(self + 0x93A6 + h) = 0;
        }
    } else {
        for (uint8_t i = 0; i != 3;) {
            func_800B1B00(W(MGR + 0x1E8) + B(self + 0x93A3 + i) * 0x9C, (void *)it, 4);
            uint32_t h = i * 2;
            i++;
            while (func_800B1EC4((void *)it) != 0) {
                uint32_t n = *(volatile uint32_t *)(it + 0x34);
                uint32_t v = *(volatile uint32_t *)(it + 0x38);
                for (uint16_t j = 0; j < n; j++, v += 4)
                    H(v + 2) = H(v + 2) - (H(self + 0x93A6 + h) >> 1);
            }
            H(self + 0x93A6 + h) = 0;
        }
    }
}

extern "C" void func_800747F4(uint8_t *self) {
    uint8_t e = B(self + 0x9374);
    if (e != NONE) {
        func_8002B37C(W(MGR + 0x2D878), e);
        B(self + 0x9374) = NONE;
    }
    e = B(self + 0x9375);
    if (e != NONE) {
        func_8002B37C(W(MGR + 0x2D878), e);
        B(self + 0x9375) = NONE;
    }
    for (uint8_t p = 0; (int)p != (int)B(MGR + 0x2D874); p++) {
        if (W(MGR + p * 0xB400 + 0xB8A8) != 0) {
            B(self + 0x9376 + p) = 0;
            func_8003BBE0(MGR + p * 0xB400 + 0xE5C);
        }
    }
    for (uint8_t i = 0; i != 3; i++)
        W(self + 0x309C + i * 0x309C) = 0;
    B(self + 0x93AC) = 0;
    W(self + 0x91D8) = 0;
}
