// Banquet special event update (0x800664BC). Plays the tablecloth animation (+8, frame +0x3098, length +0x3096,
// stage +0x309C) and when the last stage ends stops its effects and schedules the next pull 40..50 seconds away
// (+0x30D0); stages 1..3 launch a hazard (+0x30D4) at their start. The countdown restarts the cloth with its sound
// and spray effects. The hazard flies on table paths (0x80183128 / 0x8018314C, 0xC per hazard) over 100 ticks
// (kinds 1 and 2) or arcs across the hall for 160 ticks dropping splashes (kind 3, func_80066258), then rests for
// 40 ticks (4); while it flies its trail (+0x327C, direction +0x3288, length +0x32A4) and the particle emitters
// (+0x32B0.., +0x341C..) are driven, and the scenery near it is splashed.
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define H(a) (*(volatile uint16_t *)(uint32_t)(a))
#define B(a) (*(volatile uint8_t *)(uint32_t)(a))
#define F(a) (*(volatile float *)(uint32_t)(a))
#define MGR W(0x801A5B44u)
#define TICKS_PER_SEC W(0x800FC960u)
#define K(off) F(0x800F5000u + (off))
#define PATH_A 0x80183128u
#define PATH_B 0x8018314Cu
#define NONE 0xC7

extern "C" {
uint32_t func_800AF424(uint8_t *mesh);
uint16_t func_800AF42C(uint8_t *mesh, int a);
uint16_t func_800AF400(uint8_t *mesh, uint16_t a);
void func_8002B37C(uint32_t camera, int effect);
uint8_t func_8002B2E8(uint32_t camera, uint8_t *a, uint8_t *b, int c, int d);
uint32_t func_80004C18(uint32_t lo, uint32_t hi);                       // random in range
void func_8007B7F4(void *sound, uint32_t bank, int id);
void func_8007C2F0(void *sound);
float func_80004B70(void);                                             // random 0..1
void func_8004DFCC(uint32_t sfx, int id, void *pos, int a, int b, int c, uint8_t *d, float vol);
void func_80066258(uint8_t *self, uint32_t t, float *out);
float func_800037C0(float *v);                                         // vector length
void func_800037F8(float *v);                                          // normalise
int func_80031260(uint32_t scenery, uint8_t *pos, float radius);
void func_80030E64(uint32_t scenery, int object, int a, int b);
}

static inline float fmadds(float a, float b, float c) {
    float r;
    __asm__("fmadds %0, %1, %2, %3" : "=f"(r) : "f"(a), "f"(b), "f"(c));
    return r;
}

static inline void copy3(uint8_t *dst, uint32_t src) {
    W(dst + 0) = W(src + 0);
    W(dst + 8) = W(src + 8);
    W(dst + 4) = W(src + 4);
}

extern "C" void func_800664BC(uint8_t *self) {
    uint32_t home[3], snd[8];
    float splash[3];
    home[0] = W(0x800F59D8u);
    home[1] = W(0x800F59DCu);
    home[2] = W(0x800F59E0u);
    if (W(self + 0x30AC) != 0) {
        float f = F(self + 0x3098) + K(0xA2C);
        int len = (int16_t)H(self + 0x3096);
        int fi = (int)f;
        F(self + 0x3110) = K(0xA30);
        F(self + 0x3098) = f;
        F(self + 0x2064) = f - (float)fi;
        int cur = fi % len;
        H(self + 0x2068) = cur;
        H(self + 0x206A) = ((uint16_t)cur + 1) % len;
        if (B(self + 0x309C) == 0 && f > K(0xA40))
            W(self + 0x30B0) = 1;
        if (B(self + 0x309C) == 3 && F(self + 0x3098) > K(0xA44))
            W(self + 0x30B0) = 0;
        if (F(self + 0x3098) >= (float)((int16_t)H(self + 0x3096) - 1)) {
            uint8_t next = B(self + 0x309C) + 1;
            float zero = K(0xA30);
            H(self + 0x2068) = 0;
            F(self + 0x2064) = zero;
            H(self + 0x206A) = 1;
            F(self + 0x3098) = zero;
            B(self + 0x309C) = next;
            if ((int)next != (int)func_800AF424(self + 8)) {
                uint16_t r = func_800AF42C(self + 8, B(self + 0x309C));
                H(self + 0x206C) = r;
                H(self + 0x3096) = func_800AF400(self + 8, r);
            } else {
                H(self + 0x206C) = 0;
                B(self + 0x309C) = 0;
                H(self + 0x3096) = func_800AF400(self + 8, 0);
                W(self + 0x30AC) = 0;
                uint8_t e = B(self + 0x30CC);
                if (e != NONE) {
                    func_8002B37C(W(MGR + 0x2D878), e);
                    B(self + 0x30CC) = NONE;
                }
                e = B(self + 0x30CD);
                if (e != NONE) {
                    func_8002B37C(W(MGR + 0x2D878), e);
                    B(self + 0x30CD) = NONE;
                }
                uint32_t ts = TICKS_PER_SEC;
                W(self + 0x30D0) = func_80004C18(ts * 0x28, ts * 0x32);
            }
        }
        uint8_t st = B(self + 0x309C);
        if ((st == 1 || st == 2 || st == 3) && F(self + 0x3098) == K(0xA48)) {
            func_8007B7F4(snd, W(MGR + 0x2D894), 3);
            func_8007C2F0(snd);
            B(self + 0x30D4) = st;
            W(self + 0x30D8) = 0;
        }
    }
    uint32_t wait = W(self + 0x30D0);
    if (wait != 0 && W(MGR + 0x2D89C) == 0) {
        W(self + 0x30D0) = wait - 1;
        if (wait - 1 == 0) {
            W(self + 0x30AC) = 1;
            if (B(self + 0x30CC) == NONE) {
                func_8007B7F4(snd, W(MGR + 0x2D894), 1);
                func_8007C2F0(snd);
                B(self + 0x30CC) = func_8002B2E8(W(MGR + 0x2D878), self + 0x30B4, self + 0x30B4, 1, 0);
                B(self + 0x30CD) = func_8002B2E8(W(MGR + 0x2D878), self + 0x30C0, self + 0x30C0, 1, 0);
            }
        }
    }
    uint8_t h = B(self + 0x30D4);
    if ((uint32_t)(h - 1) <= 1) {
        uint32_t t = W(self + 0x30D8);
        if (t <= 0x17)
            F(self + 0x310C) = (float)t / K(0xA58);
        t = W(self + 0x30D8);
        if (t <= 7) {
            float a = (float)t / K(0xA5C);
            copy3(self + 0x30DC, (uint32_t)(self + 0x30A0));
            float b = K(0xA60) - a;
            uint32_t k = (B(self + 0x30D4) - 1) * 0xC;
            float x = F(self + 0x30A0), y = F(self + 0x30A4), z = F(self + 0x30A8);
            float m = F(PATH_A + k) * a;
            F(self + 0x30E8) = fmadds(x, b, m);
            m = F(PATH_A + 4 + k) * a;
            F(self + 0x30EC) = fmadds(y, b, m);
            m = F(PATH_A + 8 + k) * a;
            F(self + 0x30F0) = fmadds(z, b, m);
            copy3(self + 0x30F4, PATH_A - 0xC + B(self + 0x30D4) * 0xC);
            copy3(self + 0x3100, PATH_A - 0xC + B(self + 0x30D4) * 0xC);
        } else if (t <= 0x43) {
            float a = ((float)t - K(0xA64)) / K(0xA68);
            uint32_t k = (B(self + 0x30D4) - 1) * 0xC;
            float b = K(0xA60) - a;
            float m = F(PATH_B + k) * a;
            F(self + 0x30F4) = fmadds(F(PATH_A + k), b, m);
            m = F(PATH_B + 4 + k) * a;
            F(self + 0x30F8) = fmadds(F(PATH_A + 4 + k), b, m);
            m = F(PATH_B + 8 + k) * a;
            F(self + 0x30FC) = fmadds(F(PATH_A + 8 + k), b, m);
            copy3(self + 0x30DC, (uint32_t)(self + 0x30A0));
            copy3(self + 0x30E8, (uint32_t)(self + 0x30F4));
        } else if (t <= 0x4B) {
            uint32_t k = (B(self + 0x30D4) - 1) * 0xC;
            float d = K(0xA6C) - (float)t;
            float a = d * K(0xA70);
            float b = K(0xA60) - a;
            float m = F(PATH_B + k) * b;
            F(self + 0x30DC) = fmadds(F(self + 0x30A0), a, m);
            m = F(PATH_B + 4 + k) * b;
            F(self + 0x30E0) = fmadds(F(self + 0x30A4), a, m);
            m = F(PATH_B + 8 + k) * b;
            F(self + 0x30E4) = fmadds(F(self + 0x30A8), a, m);
        } else if (t <= 0x63) {
            float d = K(0xA40) - (float)t;
            F(self + 0x310C) = d / K(0xA58);
        }
        t = W(self + 0x30D8) + 1;
        W(self + 0x30D8) = t;
        if (t == 0x64)
            B(self + 0x30D4) = 0;
    } else if (h == 3) {
        uint32_t t = W(self + 0x30D8);
        if (t <= 0x17)
            F(self + 0x310C) = (float)t / K(0xA58);
        t = W(self + 0x30D8);
        if (t <= 7) {
            float a = (float)t / K(0xA5C);
            copy3(self + 0x30DC, (uint32_t)(self + 0x30A0));
            float b = K(0xA60) - a;
            uint32_t k = (B(self + 0x30D4) - 1) * 0xC;
            float x = F(self + 0x30A0), y = F(self + 0x30A4), z = F(self + 0x30A8);
            float m = F(PATH_A + k) * a;
            F(self + 0x30E8) = fmadds(x, b, m);
            m = F(PATH_A + 4 + k) * a;
            F(self + 0x30EC) = fmadds(y, b, m);
            m = F(PATH_A + 8 + k) * a;
            F(self + 0x30F0) = fmadds(z, b, m);
            copy3(self + 0x30F4, PATH_A - 0xC + B(self + 0x30D4) * 0xC);
        } else if (t <= 0x63) {
            float a = ((float)t - K(0xA64)) / K(0xA74);
            float b = K(0xA60) - a;
            F(self + 0x30F8) = K(0xA84);
            float px = b * K(0xA88);
            float pz = K(0xA8C) - px;
            float qx = b * K(0xA78);
            pz = fmadds(b, pz, K(0xA40));
            float qz = K(0xA7C) - qx;
            qz = fmadds(b, qz, K(0xA80));
            F(self + 0x30F4) = qz;
            F(self + 0x30FC) = K(0xA90) - pz;
            copy3(self + 0x30DC, (uint32_t)(self + 0x30A0));
            copy3(self + 0x30E8, (uint32_t)(self + 0x30F4));
        } else if (t <= 0x6B) {
            uint32_t k = (B(self + 0x30D4) - 1) * 0xC;
            float d = K(0xA94) - (float)t;
            float a = d * K(0xA70);
            float b = K(0xA60) - a;
            float m = F(PATH_B + k) * b;
            F(self + 0x30DC) = fmadds(F(self + 0x30A0), a, m);
            m = F(PATH_B + 4 + k) * b;
            F(self + 0x30E0) = fmadds(F(self + 0x30A4), a, m);
            m = F(PATH_B + 8 + k) * b;
            F(self + 0x30E4) = fmadds(F(self + 0x30A8), a, m);
        } else if (t <= 0x9F) {
            float d = K(0xA98) - (float)t;
            float a = d / K(0xA9C);
            uint32_t k = (B(self + 0x30D4) - 1) * 0xC;
            float hz = *(volatile float *)&home[2];
            float hx = *(volatile float *)&home[0];
            float hy = *(volatile float *)&home[1];
            F(self + 0x310C) = a;
            float b = K(0xA60) - a;
            float mx = hx * b, my = hy * b, mz = hz * b;
            F(self + 0x30F4) = fmadds(F(PATH_B + k), a, mx);
            F(self + 0x30F8) = fmadds(F(PATH_B + 4 + k), a, my);
            F(self + 0x30FC) = fmadds(F(PATH_B + 8 + k), a, mz);
        }
        t = W(self + 0x30D8);
        if (t <= 0x6B) {
            F(self + 0x3110) = K(0xAA0);
        } else {
            float d = (float)t - K(0xAA4);
            float q = d / K(0xA9C);
            float m = q * K(0xAA8);
            F(self + 0x3110) = K(0xAA0) - m;
        }
        t = W(self + 0x30D8);
        if (t - 9 <= 0x96 && t == t / 10 * 10) {
            if (t > 0x82 || (t & 7) == 0) {
                float up = K(0xAAC);
                F(self + 0x30F8) = F(self + 0x30F8) + up;
                uint32_t sfx = W(MGR + 0x2D888);
                float r = func_80004B70();
                func_8004DFCC(sfx, 0x22, self + 0x30F4, 0, 0, 0, 0, r + K(0xA60));
                F(self + 0x30F8) = F(self + 0x30F8) - up;
            } else {
                func_80066258(self, t + 0x18, splash);
                uint32_t sfx = W(MGR + 0x2D888);
                float r = func_80004B70();
                func_8004DFCC(sfx, 0x22, splash, 0, 0, 0, 0, r + K(0xA60));
            }
        }
        t = W(self + 0x30D8) + 1;
        W(self + 0x30D8) = t;
        if (t == 0xA0) {
            B(self + 0x30D4) = 4;
            W(self + 0x30D8) = 0;
            W(self + 0x30F4) = home[0];
            W(self + 0x30FC) = home[2];
            W(self + 0x30F8) = home[1];
        }
    } else if (h == 4) {
        uint32_t t = W(self + 0x30D8) + 1;
        W(self + 0x30D8) = t;
        if (t == 0x28)
            B(self + 0x30D4) = 0;
    }
    if (B(self + 0x30D4) != 0) {
        float tail = K(0xAB4), back = K(0xAB0);
        float hx = F(self + 0x30E8), hy = F(self + 0x30EC), hz = F(self + 0x30F0);
        float mx = hx * tail, my = hy * tail, mz = hz * tail;
        float sx = fmadds(F(self + 0x30DC), back, mx);
        float sy = fmadds(F(self + 0x30E0), back, my);
        F(self + 0x327C) = sx;
        float sz = fmadds(F(self + 0x30E4), back, mz);
        F(self + 0x3280) = sy;
        F(self + 0x3284) = sz;
        F(self + 0x3288) = hx - sx;
        F(self + 0x328C) = hy - sy;
        F(self + 0x3290) = hz - sz;
        F(self + 0x32A4) = func_800037C0((float *)(self + 0x3288));
        func_800037F8((float *)(self + 0x3288));
        if (W(self + 0x30D8) == 4 && B(self + 0x30D4) != 4) {
            B(self + 0x32B1) = 6;
            B(self + 0x32B0) = 3;
            for (int n = 0; n < 4; n++)
                func_8004DFCC(W(MGR + 0x2D888), 9, 0, 0xE, 0, 1, self + 0x3114, tail);
        }
        uint8_t k = B(self + 0x30D4);
        if (k == 3 && W(self + 0x30D8) == 0x96) {
            B(self + 0x32B0) = 5;
        } else if (k <= 2) {
            if (W(self + 0x30D8) == 0x48)
                B(self + 0x32B0) = 5;
            if (B(self + 0x30D4) <= 2 && W(self + 0x30D8) == 0x52)
                B(self + 0x3450) = 5;
        }
        k = B(self + 0x30D4);
        if (k == 1 || k == 2) {
            copy3(self + 0x341C, (uint32_t)(self + 0x30F4));
            float lift = K(0xAAC);
            float w = K(0xAB8);
            F(self + 0x3424) = F(self + 0x3424) + lift;
            F(self + 0x342C) = w;
            F(self + 0x3430) = K(0xABC);
            F(self + 0x3444) = K(0xAC0);
            F(self + 0x3428) = w;
        }
        if (W(self + 0x30D8) == 4 && B(self + 0x30D4) <= 2) {
            B(self + 0x3450) = 3;
            B(self + 0x3451) = 3;
            func_8004DFCC(W(MGR + 0x2D888), 9, 0, 0, 0, 1, self + 0x32B4, K(0xAC4));
        }
        if (W(self + 0x30D8) == 0x9F && B(self + 0x30D4) == 3) {
            B(self + 0x3450) = 3;
            W(self + 0x341C) = home[0];
            W(self + 0x3424) = home[2];
            W(self + 0x3420) = home[1];
            float lift = K(0xAAC), zero = K(0xA30);
            F(self + 0x3420) = F(self + 0x3420) - lift;
            F(self + 0x342C) = K(0xA60);
            F(self + 0x3430) = zero;
            F(self + 0x3444) = K(0xAC8);
            F(self + 0x3428) = zero;
            func_8004DFCC(W(MGR + 0x2D888), 9, 0, 0, 0, 1, self + 0x32B4, K(0xAC4));
        }
        if (W(self + 0x30D8) == 0x27 && B(self + 0x30D4) == 4)
            B(self + 0x3450) = 5;
    }
    if ((uint32_t)(B(self + 0x30D4) - 1) <= 2) {
        int obj = func_80031260(W(MGR + 0x2D87C), self + 0x30F4, K(0xAAC));
        if (obj != 0x63)
            func_80030E64(W(MGR + 0x2D87C), obj, 8, 0);
    }
}
