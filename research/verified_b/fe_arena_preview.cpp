// Front-end arena preview transition (0x80012E94 token scroll, 0x80012F40 update). The preview object keeps a
// token list +0x144 whose vertex v coordinates scroll by +0x1AC / 2 per remaining frame (+0x1A8, offset +0x1A4),
// a fade byte +0x1B0, the transition state +0x1B1 (0 fade in and start the arena music, 1 accelerate, 2 wait for a
// player to confirm, 3 decelerate, 4 confirmed), the arena to select +0x1B2, the direction +0x1B3, the speed
// +0x19C, the remaining distance +0x1A0 and the slide vector +0x190 applied to two corner positions.
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define H(a) (*(volatile uint16_t *)(uint32_t)(a))
#define B(a) (*(volatile uint8_t *)(uint32_t)(a))
#define F(a) (*(volatile float *)(uint32_t)(a))
#define MGR W(0x801A5B44u)
#define FE W(MGR + 0x518)

extern "C" {
void func_800B1B00(uint32_t tokens, void *it, int kind);               // token iterator: first
int func_800B1EC4(void *it);                                           // token iterator: next
void func_8007AB14(uint32_t bank, int arena);                          // arena music
int func_800065AC(uint32_t pads, int button, int pad);
void func_80013C78(uint8_t *self, float x, float y, float z);
void func_80013974(uint8_t *self, float x, float y, float z);
}

extern "C" void func_80012E94(uint8_t *self) {
    struct {
        uint8_t state[0x34];
        uint32_t count;         // +0x34
        uint8_t *uv;            // +0x38
    } it;
    int frames = W(self + 0x1A8);
    if (frames <= 0)
        return;
    W(self + 0x1A8) = frames - 1;
    func_800B1B00(W(self + 0x144), &it, 4);
    while (func_800B1EC4(&it) != 0) {
        W(self + 0x1A4) = W(self + 0x1A4) + W(self + 0x1AC);
        uint32_t n = *(volatile uint32_t *)&it.count;
        uint8_t *uv = *(uint8_t *volatile *)&it.uv;
        for (uint32_t i = 0; i < n; i++, uv += 4)
            H(uv + 2) = H(uv + 2) + ((int)W(self + 0x1AC) >> 1);
    }
}

extern "C" void func_80012F40(uint8_t *self) {
    func_80012E94(self);
    switch (B(self + 0x1B1)) {
    case 0: {
        uint32_t fade = B(self + 0x1B0) + 2;
        B(self + 0x1B0) = fade;
        if (fade & 0x80) {
            if (W(0x801738BCu) == 0) {
                W(0x801738BCu) = 1;
                func_8007AB14(W(MGR + 0x2D894), B(FE + 0x5BD));
            }
            B(self + 0x1B0) = 0x7F;
        }
        break;
    }
    case 1: {
        float v = F(self + 0x19C) * F(0x800F14B8u);
        float top = F(0x800F14BCu);
        F(self + 0x19C) = v;
        if (v > top) {
            F(self + 0x19C) = top;
            B(self + 0x1B1) = 2;
        }
        break;
    }
    case 2: {
        F(self + 0x19C) = F(0x800F14BCu);
        if (F(self + 0x1A0) < F(0x800F14C0u)) {
            int confirmed = 0;
            for (int t = 0; t < B(FE + 0x5BC); t++)
                for (int j = 0; j < B(FE + 0x563 + t * 0x17); j++) {
                    uint32_t idx = j + t * 0x17;
                    if (B(FE + 0x560 + idx) == 0) {
                        int pad = B(FE + 0x56E + idx);
                        int r = B(self + 0x1B3) == 0 ? func_800065AC(W(MGR + 0x4FC), 4, pad)
                                                     : func_800065AC(W(MGR + 0x4FC), 3, pad);
                        if (r != 0)
                            confirmed = 1;
                    }
                }
            B(self + 0x1B1) = confirmed ? 4 : 3;
        }
        break;
    }
    case 3: {
        float v = F(self + 0x19C) * F(0x800F14C4u);
        float bottom = F(0x800F14C8u);
        W(0x801A5B24u) = 0;
        F(self + 0x19C) = v;
        if (v < bottom)
            F(self + 0x19C) = bottom;
        break;
    }
    case 4:
        W(0x801A5B24u) = 1;
        B(self + 0x1B0) = 0;
        break;
    }
    float speed = F(self + 0x19C);
    float zero = F(0x800F14CCu);
    float left = F(self + 0x1A0) - speed;
    F(self + 0x1A0) = left;
    if (left < zero) {
        if (B(self + 0x1B1) == 0)
            return;
        B(FE + 0x5BD) = B(self + 0x1B2);
        B(self + 0x1B1) = 0;
        if (W(0x801A5B24u) != 0) {
            float s = F(self + 0x19C);
            float x = F(self + 0x190) * s, y = F(self + 0x194) * s, z = F(self + 0x198) * s;
            if (B(self + 0x1B3) == 0)
                func_80013C78(self, x, y, z);
            else
                func_80013974(self, x, y, z);
        } else {
            F(self + 0x190) = zero;
            F(self + 0x148) = zero;
            F(self + 0x160) = zero;
            F(self + 0x178) = zero;
            F(self + 0x154) = zero;
            F(self + 0x16C) = zero;
            F(self + 0x184) = zero;
            F(self + 0x198) = zero;
            F(self + 0x194) = zero;
            W(0x801738BCu) = 0;
            B(self + 0x1B0) = 0;
        }
    } else {
        float dx = F(self + 0x190) * speed, dy = F(self + 0x194) * speed, dz = F(self + 0x198) * speed;
        F(self + 0x148) = F(self + 0x148) + dx;
        F(self + 0x160) = F(self + 0x160) + dy;
        F(self + 0x178) = F(self + 0x178) + dz;
        F(self + 0x154) = F(self + 0x154) + dx;
        F(self + 0x16C) = F(self + 0x16C) + dy;
        F(self + 0x184) = F(self + 0x184) + dz;
    }
}
