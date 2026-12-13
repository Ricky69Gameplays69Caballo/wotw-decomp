// Swarm special event leader (0x80071E5C): moves the point the swarm follows (+0x20) by swarm state (+0xF54) and
// records it in the 20-point trail ring (+0x44, head +0x134). Hunting (2): the nearest active player close enough
// is attacked (state 3, sting sound and func_80046768 on him); otherwise the leader steers at a nearby player,
// wanders at random, keeps below its ceiling, bounces off the scenery (func_8002C414) and moves. Gathering (1)
// circles the arena on the phase +0x14; attacking (3) follows the target player; leaving (4) spirals up for 100
// ticks and then parks below the camera.
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define B(a) (*(volatile uint8_t *)(uint32_t)(a))
#define F(a) (*(volatile float *)(uint32_t)(a))
#define D(a) (*(volatile double *)(uint32_t)(a))
#define MGR W(0x801A5B44u)
#define K(off) F(0x800F6000u + (off))

extern "C" {
float func_800037C0(float *v);                                         // vector length
void func_800037F8(float *v);                                          // normalise
float func_80004B70(void);                                             // random 0..1
void func_80046768(uint32_t player, int a);
void func_8007B7F4(void *sound, uint32_t bank, int id);
void func_8007C2F0(void *sound);
int func_8002C414(uint32_t scenery, uint8_t *pos, uint8_t *vel, int a, int b, int c, int d, int e, int f, int g,
                  int h, int i);
float func_800813EC(float a);                                          // cosf
float func_800814EC(float a);                                          // sinf
}

static inline float fmadds(float a, float b, float c) {
    float r;
    __asm__("fmadds %0, %1, %2, %3" : "=f"(r) : "f"(a), "f"(b), "f"(c));
    return r;
}

extern "C" void func_80071E5C(uint8_t *self) {
    uint8_t st = B(self + 0xF54);
    if (st == 2) {
        int found = 0;
        float best = K(0x3A4);
        float v[3], seen[3];
        uint32_t snd[8];
        for (uint8_t p = 0; (int)p != (int)B(MGR + 0x2D874); p++) {
            uint32_t pl = MGR + p * 0xB400;
            if (W(pl + 0xB8A8) == 0)
                continue;
            *(volatile uint32_t *)&v[0] = W(pl + 0xB4F4);
            *(volatile uint32_t *)&v[1] = W(pl + 0xB4F8);
            *(volatile uint32_t *)&v[2] = W(pl + 0xB4FC);
            *(volatile float *)&v[0] = v[0] - F(self + 0x20);
            *(volatile float *)&v[1] = v[1] - F(self + 0x24);
            *(volatile float *)&v[2] = v[2] - F(self + 0x28);
            float d = func_800037C0(v);
            if (!(d < best))
                continue;
            best = d;
            if (d < K(0x3A8)) {
                B(self + 0x138) = p;
                B(self + 0xF54) = 3;
                F(self + 0x14) = K(0x3AC);
                W(self + 4) = 0;
                func_80046768(MGR + p * 0xB400 + 0x8D10, 3);
                func_8007B7F4(snd, W(MGR + 0x2D894), 4);
                func_8007C2F0(snd);
            } else if (d < K(0x3B0)) {
                found = 1;
                for (int j = 0; j < 3; j++)
                    *(volatile uint32_t *)&seen[j] = *(volatile uint32_t *)&v[j];
            }
        }
        if (found) {
            F(self + 0x38) = F(self + 0x38) + *(volatile float *)&seen[0];
            F(self + 0x3C) = F(self + 0x3C) + *(volatile float *)&seen[1];
            F(self + 0x40) = F(self + 0x40) + *(volatile float *)&seen[2];
        }
        float half = K(0x3B4), slow = K(0x3B8);
        F(self + 0x38) = F(self + 0x38) + (func_80004B70() - half) / slow;
        F(self + 0x3C) = F(self + 0x3C) + (func_80004B70() - half) / slow;
        F(self + 0x40) = F(self + 0x40) + (func_80004B70() - half) / slow;
        if (F(self + 0x24) > K(0x3BC))
            F(self + 0x3C) = F(self + 0x3C) - slow;
        func_800037F8((float *)(self + 0x38));
        F(self + 0x2C) = F(self + 0x2C) + F(self + 0x38);
        F(self + 0x30) = F(self + 0x30) + F(self + 0x3C);
        F(self + 0x34) = F(self + 0x34) + F(self + 0x40);
        float s = func_800037C0((float *)(self + 0x2C)) * slow;
        if (found)
            s = (float)((double)s / D(0x800F63C0u));
        if (s != K(0x3AC)) {
            float x = F(self + 0x2C), y = F(self + 0x30), z = F(self + 0x34);
            F(self + 0x2C) = x / s;
            F(self + 0x34) = z / s;
            F(self + 0x30) = y / s;
        }
        if (func_8002C414(W(MGR + 0x2D87C), self + 0x18, self + 0x2C, 1, 0, 0, 0, 0, 0, 0, 0, 0) != 0) {
            F(self + 0x38) = func_80004B70() - half;
            F(self + 0x3C) = func_80004B70() + half;
            F(self + 0x40) = func_80004B70() - half;
            func_800037F8((float *)(self + 0x38));
        }
        F(self + 0x20) = F(self + 0x20) + F(self + 0x2C);
        F(self + 0x24) = F(self + 0x24) + F(self + 0x30);
        F(self + 0x28) = F(self + 0x28) + F(self + 0x34);
    } else if (st == 1) {
        float span = K(0x3C8), turn = K(0x3CC);
        float c = func_800813EC(F(self + 0x14) / span * turn);
        float s = func_800814EC(F(self + 0x14) / span * turn);
        float r = K(0x3B8);
        float ph = F(self + 0x14);
        F(self + 0x20) = fmadds(c, r, K(0x3D0));
        F(self + 0x24) = K(0x3D4);
        F(self + 0x28) = fmadds(s, r, K(0x3D8));
        F(self + 0x14) = ph + K(0x3DC);
    } else if (st == 3) {
        uint32_t pl = MGR + B(self + 0x138) * 0xB400;
        W(self + 0x20) = W(pl + 0xB814);
        W(self + 0x24) = W(pl + 0xB818);
        W(self + 0x28) = W(pl + 0xB81C);
    } else if (st == 4) {
        uint32_t t = W(self + 4);
        if (t <= 0x63) {
            float span = K(0x3C8), turn = K(0x3CC), top = K(0x3D4);
            float a = F(self + 0x14) / span;
            float rise = (float)t / top;
            float c = func_800813EC(a * turn);
            float s = func_800814EC(F(self + 0x14) / span * turn);
            float ph = F(self + 0x14);
            float r = K(0x3BC);
            F(self + 0x28) = fmadds(s, r, r);
            F(self + 0x14) = ph + K(0x3A8);
            F(self + 0x24) = fmadds(rise, top, K(0x3B8));
            F(self + 0x20) = fmadds(c, r, r);
        } else {
            float drop = K(0x3E8);
            uint32_t cam = MGR + 0x2D878;
            F(self + 0x20) = F(W(cam) + 0x2F8);
            F(self + 0x24) = F(W(cam) + 0x2FC) - drop;
            F(self + 0x28) = F(W(cam) + 0x300);
        }
    }
    uint8_t *slot = self + 0x44 + B(self + 0x134) * 0xC;
    W(slot + 0) = W(self + 0x20);
    W(slot + 8) = W(self + 0x28);
    W(slot + 4) = W(self + 0x24);
    B(self + 0x134) = (uint8_t)(B(self + 0x134) + 1) % 20;
}
