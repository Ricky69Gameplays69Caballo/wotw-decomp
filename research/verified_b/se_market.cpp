// SpecialEvents/SE_Market: shutter / lighting state of the market arena (0x80070B64, func_80070B64). A player stepping near
// the switch (squared XZ distance) starts a transition to phase 2; phases cycle on timers (this+0x18C), a transition lasts
// this+0x186 ticks and cross-fades the light level (this+0x188) between the phase tables, and the first two shutter models
// (geometry ids at this+0x180) scroll their texture V coordinates every frame.
#include <stdint.h>
extern "C" {

int func_80004C18(int lo, int hi);                                      // DUN_RandomNumber
void func_80043A08(uint8_t *player);                                    // player triggered the switch
void func_8007B7F4(uint8_t *snd, uint32_t bank, uint32_t id);           // prepare a sound
void func_8007C274(uint8_t *handle, uint8_t *snd);                      // keep a handle to it
void func_8007C2F0(uint8_t *snd);                                       // play it
void func_8007B9D4(uint32_t bank, uint8_t *handle);                     // stop a sound
void func_800B1B00(uint8_t *geo, uint8_t *it, uint32_t what);           // start iterating a model's texture coordinates
int func_800B1EC4(uint8_t *it);                                         // next block (count +0x34, data +0x38)
void func_800706C4(uint8_t *self, uint32_t flag);

#define MGR (*(uint8_t **)0x801A5B44u)
#define B(p, o) (*(uint8_t *)((uint8_t *)(p) + (o)))
#define H(p, o) (*(uint16_t *)((uint8_t *)(p) + (o)))
#define W(p, o) (*(uint32_t *)((uint8_t *)(p) + (o)))
#define F(p, o) (*(float *)((uint8_t *)(p) + (o)))
#define K(a) (*(const float *)(a))
#define TICKS_PER_SEC (*(const uint32_t *)0x800FC960u)

void func_80070B64(uint8_t *self) {
    float level[3], light[3];
    uint8_t snd[8], it[0x40];
    uint32_t p, i, st;
    for (i = 0; i < 3; i++) {
        W(level, i * 4) = W(0x800F62F0u, i * 4);
        W(light, i * 4) = W(0x800F62FCu, i * 4);
    }
    if (B(self, 0x185) == 0 && B(self, 0x183) == 0) {
        for (p = 0; p != B(MGR + 0x30000, -0x278C); p = (uint8_t)(p + 1)) {
            uint8_t *pb = MGR + p * 0xB400;
            if (W(pb + 0x10000, -0x4758) != 0) {
                uint8_t *q = pb + 0x520 + 0x10000;
                float dz = F(q, -0x4D04) - K(0x800F630Cu), dx = F(q, -0x4D0C) - K(0x800F6308u);
                float d2;
                __asm__("fmadds %0,%1,%1,%2" : "=f"(d2) : "f"(dx), "f"(dz * dz));
                if (d2 < K(0x800F6310u)) {
                    B(self, 0x185) = 1;
                    B(self, 0x184) = 2;
                    B(self, 0x186) = 0x14;
                    func_80043A08(MGR + p * 0xB400 + 0x520);
                    func_8007B7F4(snd, W(MGR + 0x30000, -0x276C), 5);
                    func_8007C274(self + 0x16C, snd);
                    func_8007C2F0(snd);
                    W(self, 0x168) = 1;
                }
            }
        }
    }
    if (B(self, 0x185) == 1) {
        B(self, 0x186) = B(self, 0x186) - 1;
        if (B(self, 0x186) == 0) {
            uint32_t m = B(self, 0x184);
            B(self, 0x185) = 0;
            B(self, 0x183) = m;
            if (m == 0) H(self, 0x18C) = func_80004C18(TICKS_PER_SEC * 5, TICKS_PER_SEC * 10);
            else if (m == 1) H(self, 0x18C) = func_80004C18(TICKS_PER_SEC * 10, TICKS_PER_SEC * 15);
            else if (m == 2) H(self, 0x18C) = TICKS_PER_SEC + TICKS_PER_SEC;
        }
    }
    if (B(self, 0x185) == 0) {
        H(self, 0x18C) = H(self, 0x18C) - 1;
        if (H(self, 0x18C) == 0) {
            uint32_t m = B(self, 0x183);
            B(self, 0x185) = 1;
            B(self, 0x186) = 0x28;
            if (m == 0) {
                B(self, 0x184) = 1;
            } else if (m == 1) {
                B(self, 0x184) = 0;
            } else if (m == 2) {
                B(self, 0x184) = 1;
                H(self, 0x17C) = *(const uint16_t *)0x800FC962u;
            }
        }
    }
    if ((int16_t)H(self, 0x17C) > 0) {
        H(self, 0x17C) = H(self, 0x17C) - 1;
        if ((int16_t)H(self, 0x17C) == 0 && W(self, 0x168) != 0) {
            W(self, 0x168) = 0;
            func_8007B9D4(W(MGR + 0x30000, -0x276C), self + 0x16C);
        }
    }
    st = B(self, 0x185);
    if (st == 0) {
        F((uint8_t *)W(MGR + 0x30000, -0x2778), 0x7C) = level[B(self, 0x183)];
        F(self, 0x188) = light[B(self, 0x183)];
    } else if (st == 1) {
        float a = (float)B(self, 0x186) / K(0x800F6320u), r;
        F((uint8_t *)W(MGR + 0x30000, -0x2778), 0x7C) = level[B(self, 0x184)];
        __asm__("fmadds %0,%1,%2,%3" : "=f"(r) : "f"(light[B(self, 0x183)]), "f"(a), "f"(light[B(self, 0x184)] * (K(0x800F6324u) - a)));
        F(self, 0x188) = r;
    }
    for (i = 0; i != 2; i++) {
        uint32_t step = i == 0 ? 0x20 : 0xD0;
        func_800B1B00((uint8_t *)W(MGR, 0x1E8) + B(self + 0x180, i) * 0x9C, it, 4);
        while (func_800B1EC4(it) != 0) {
            uint32_t n = W(it, 0x34), k;
            uint8_t *uv = (uint8_t *)W(it, 0x38);
            for (k = 0; k < n; k = (uint16_t)(k + 1)) {
                H(uv, 2) = H(uv, 2) - (step >> 1);
                uv += 4;
            }
        }
        H(self + 0x18E, i * 2) = H(self + 0x18E, i * 2) + step;
    }
    func_800706C4(self, 1);
}
}
