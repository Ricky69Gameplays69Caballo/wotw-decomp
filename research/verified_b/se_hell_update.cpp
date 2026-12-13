// Hell special event update (0x8006DDF0). Steps the animation list (one frame every second tick, looping), then for
// each active player: one who falls below the pit level is caught (func_80043658), held for two seconds with a
// camera effect on his position, and then thrown back to a spawn point (the two arena points W(MGR+0x4BC + c * 4),
// else a fixed fallback); a candidate point is abandoned as soon as one of the player's opponents stands nearer than
// the minimum distance.
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define B(a) (*(volatile uint8_t *)(uint32_t)(a))
#define F(a) (*(volatile float *)(uint32_t)(a))
#define MGR W(0x801A5B44u)
#define TICKS_PER_SEC W(0x800FC960u)
#define K(off) F(0x800F6000u + (off))
#define NONE 0xC7

extern "C" {
void func_800AE6F4(uint32_t scene, uint32_t anim, uint32_t frame);
float func_800037C0(float *v);                                         // vector length
void func_8002B37C(uint32_t camera, int effect);
void func_80043814(uint32_t player, float *pos, float k);
void func_80043658(uint32_t player);
uint8_t func_8002B2E8(uint32_t camera, float *a, float *b, int c, int d);
}

extern "C" void func_8006DDF0(uint8_t *self) {
    uint32_t rec = W(self + 0x14);
    for (uint8_t i = 0; (int)i != (int)W(self + 8); i++, rec += 0x20) {
        func_800AE6F4(MGR + 0x1E0, rec, W(self + 0x18 + i * 4));
        uint8_t t = B(self + 0x1C + i) + 1;
        B(self + 0x1C + i) = t;
        if (t == 2) {
            B(self + 0x1C + i) = 0;
            int fr = W(self + 0x18 + i * 4) + 1;
            W(self + 0x18 + i * 4) = fr;
            if (fr == (int)W(rec + 8))
                W(self + 0x18 + i * 4) = W(rec + 4);
        }
    }
    float pit = K(0xB4);
    for (uint8_t p = 0; p != 4; p++) {
        uint32_t pl = MGR + p * 0xB400;
        if (W(pl + 0xB8A8) == 0)
            continue;
        uint8_t *slot = self + p * 0x18;
        if (W(slot + 0x24) != 0) {
            uint8_t t = B(slot + 0x28) - 1;
            B(slot + 0x28) = t;
            if (t != 0)
                continue;
            float v[3];
            float side = K(0xA4), height = K(0xA8);
            for (uint8_t c = 0; c != 3; c++) {
                if (c != 2) {
                    uint32_t pt = W(MGR + 0x4BC + c * 4);
                    for (int j = 0; j < 3; j++)
                        *(volatile uint32_t *)&v[j] = W(pt + j * 4);
                } else {
                    v[0] = side;
                    v[1] = height;
                    v[2] = side;
                }
                int ok = 1;
                float up = K(0xAC), near = K(0xB0);
                for (uint8_t j = 0; j < B(MGR + p * 0xB400 + 0xB8B2); j++) {
                    float d[3];
                    uint32_t other = W(MGR + 0xB8B4 + p * 0xB400 + j * 4);
                    d[0] = v[0] - F(other + 0xB2F4);
                    d[1] = v[1] - F(W(MGR + 0xB8B4 + p * 0xB400 + j * 4) + 0xB2F8);
                    *(volatile float *)&d[1] = d[1];
                    d[1] = up;
                    d[2] = v[2] - F(W(MGR + 0xB8B4 + p * 0xB400 + j * 4) + 0xB2FC);
                    if (func_800037C0(d) < near)
                        ok = 0;
                }
                if (ok == 0)
                    break;
            }
            uint8_t effect = B(slot + 0x38);
            if (effect != NONE) {
                func_8002B37C(W(MGR + 0x2D878), effect);
                B(slot + 0x38) = NONE;
            }
            func_80043814(MGR + p * 0xB400 + 0x520, v, K(0xAC));
            W(slot + 0x24) = 0;
        } else {
            if (!(F(pl + 0xB818) < pit))
                continue;
            func_80043658(pl + 0x520);
            B(slot + 0x28) = TICKS_PER_SEC * 2;
            uint32_t pt = W(MGR + 0x4BC + p * 4);
            for (int j = 0; j < 3; j++)
                W(slot + 0x2C + j * 4) = W(pt + j * 4);
            if (B(slot + 0x38) == NONE)
                B(slot + 0x38) = func_8002B2E8(W(MGR + 0x2D878), (float *)(slot + 0x2C), (float *)(slot + 0x2C), 1, 0);
            W(slot + 0x24) = 1;
        }
    }
}
