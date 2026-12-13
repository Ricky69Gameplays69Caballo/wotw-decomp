// SpecialEvents/SE_WildWest: twister event update (0x80077ED4, func_80077ED4). State this+0xC4: 0 wait for the random
// start (this+0x84), 1 warning (camera focus, wind sounds) for 180 ticks, 2 twister follows a random path (this+0xCC,
// position this+0xC08) pulling players in (inside the funnel they are caught: they orbit for up to 6 s, then are thrown
// towards the arena point farthest from both the twister and the nearest rival), 3 wind-down. Also animates the tumbleweed
// objects (this+4 / this+0xC, frames this+0x18), scrolls the twister textures and spins its debris.
#include <stdint.h>
extern "C" {

void func_800AE684(uint8_t *ctx, uint8_t *anim, uint32_t frame);        // pose an animated object
void func_800B1B00(uint8_t *geo, uint8_t *it, uint32_t what);           // iterate a model's texture coordinates
int func_800B1EC4(uint8_t *it);                                         // next block (count +0x34, data +0x38)
void func_80077A48(uint8_t *self, uint32_t flag);                       // place the twister models
int func_80004C18(int lo, int hi);                                      // DUN_RandomNumber
void func_8004378C(uint8_t *player, float *pos, float angle);           // hold a caught player in the funnel
void func_80043814(uint8_t *player, float *target);                     // throw the player out
void func_80043620(uint8_t *player, float *pull);                       // pull the player
void func_80043658(uint8_t *player);                                    // catch the player
int func_8002B2E8(uint8_t *camera, uint8_t *pos, uint8_t *target, uint32_t a, uint32_t b);
void func_8002B37C(uint8_t *camera, uint32_t id);
void func_8002AB00(uint8_t *camera, uint32_t time, uint32_t mode, float amount);
void func_8007B7F4(uint8_t *snd, uint32_t bank, uint32_t id);
void func_8007C274(uint8_t *handle, uint8_t *snd);
void func_8007C2F0(uint8_t *snd);
void func_8007B9D4(uint32_t bank, uint8_t *handle);
void func_80079E4C(uint8_t *path, uint8_t *spline);
void func_8007A30C(uint8_t *path, uint32_t node, float *prog, float *pos, float *dir);
int func_8007A3D8(uint8_t *path, float *prog, float *pos, float *dir, float speed);
void func_8004DFCC(uint8_t *sfx, uint32_t type, float *pos, float scale, uint32_t player, uint8_t *mat, uint32_t alt, void *data);

#define MGR (*(uint8_t **)0x801A5B44u)
#define B(p, o) (*(uint8_t *)((uint8_t *)(p) + (o)))
#define H(p, o) (*(uint16_t *)((uint8_t *)(p) + (o)))
#define W(p, o) (*(uint32_t *)((uint8_t *)(p) + (o)))
#define F(p, o) (*(float *)((uint8_t *)(p) + (o)))
#define K(a) (*(const float *)(0x800F0000u + (a)))
#define CAM ((uint8_t *)W(MGR + 0x30000, -0x2788))
#define BANK W(MGR + 0x30000, -0x276C)
#define NPLAYERS B(MGR + 0x30000, -0x278C)
#define TICKS_PER_SEC (*(const uint32_t *)0x800FC960u)
#define SIN_T ((const float *)0x800FB660u)
#define COS_T ((const float *)0x800FBC00u)

static inline float fmadds(float a, float b, float c) {
    float r;
    __asm__("fmadds %0,%1,%2,%3" : "=f"(r) : "f"(a), "f"(b), "f"(c));
    return r;
}

static inline void copy3(void *d, const void *s) {
    W(d, 0) = W(s, 0);
    W(d, 4) = W(s, 4);
    W(d, 8) = W(s, 8);
}

// squared distance; the differences are left in tmp (the original computes them through that stack slot)
static inline float dist2(float *tmp, const float *a, const float *b) {
    tmp[0] = a[0] - b[0];
    tmp[1] = a[1] - b[1];
    tmp[2] = a[2] - b[2];
    return fmadds(tmp[2], tmp[2], fmadds(tmp[0], tmp[0], tmp[1] * tmp[1]));
}

static inline void scroll_uv(uint8_t *geo, uint8_t *it, uint32_t add) {
    func_800B1B00(geo, it, 4);
    while (func_800B1EC4(it) != 0) {
        uint32_t n = W(it, 0x34), k;
        uint8_t *uv = (uint8_t *)W(it, 0x38);
        for (k = 0; k < n; k = (uint16_t)(k + 1)) {
            H(uv, 0) = H(uv, 0) + add;
            uv += 4;
        }
    }
}

void func_80077ED4(uint8_t *self) {
    uint8_t it[0x40];
    float v48[4];               // player offsets; also the sound descriptor (same stack slot)
    float targets[15], best[3], other[3];
    uint8_t *snd = (uint8_t *)v48;
    uint32_t i, p;
    uint8_t *a;
    if (W(self, 0xC8) == 0 || W(MGR + 0x30000, -0x2764) != 0) W(self, 0x80) = 0;
    a = (uint8_t *)W(self, 0xC);
    for (i = 0; i != W(self, 4); i = (uint8_t)(i + 1)) {
        uint32_t lo, hi, f;
        func_800AE684((uint8_t *)W(MGR + 0x30000, -0x2784) + 0x201C, a, W(self + 0x18, i * 4));
        W(self + 0x18, i * 4) = W(self + 0x18, i * 4) + 1;
        if (B(self, 0xC4) == 0) {
            lo = 0;
            hi = i == *(const uint32_t *)0x801833A8u ? 0x72 : 0x78;
        } else {
            lo = i == *(const uint32_t *)0x801833A8u ? 0x72 : 0x78;
            hi = W(a, 8);
        }
        f = W(self + 0x18, i * 4);
        if (f == hi || f == W(a, 8)) W(self + 0x18, i * 4) = lo;
        a += 0x20;
    }
    if (B(self, 0xC4) == 2) {
        uint32_t t, ang;
        W(self, 0xC44) = W(self, 0xC44) + 1;
        if (W(self, 0xC44) == 0xA0) W(self, 0xC44) = 0;
        t = W(self, 0xC44);
        ang = t * 0x168 / 0xA0;
        W(self, 0xC3C) = ang;
        W(self, 0xC40) = (ang * 3) % 0x168;
        if (t <= 0x23) {
            float f = (float)t;
            F(self, 0xC4C) = K(0x68F0) - f * K(0x68F4) / K(0x68EC);
            F(self, 0xC48) = f * K(0x68E8) / K(0x68EC) + K(0x68F0);
        } else if (t <= 0x45) {
            float f = (float)t - K(0x68EC);
            F(self, 0xC4C) = K(0x6908) - f * K(0x6904) / K(0x68FC);
            F(self, 0xC48) = K(0x6900) - f * K(0x68F8) / K(0x68FC);
        } else if (t <= 0x6B) {
            float f = (float)t - K(0x690C);
            F(self, 0xC4C) = f * K(0x68E8) / K(0x6914) + K(0x691C);
            F(self, 0xC48) = f * K(0x6910) / K(0x6914) + K(0x6918);
        } else {
            float f = (float)t - K(0x6920);
            F(self, 0xC4C) = f * K(0x6930) / K(0x6928) + K(0x6934);
            F(self, 0xC48) = K(0x692C) - f * K(0x6924) / K(0x6928);
        }
        for (i = 0; i != 3; i = (uint16_t)(i + 1)) {
            uint32_t step = i == 0 ? 0x200 : 0xF0;
            scroll_uv((uint8_t *)W(MGR, 0x1E8) + B(self + 0x40, i) * 0x9C, it, step >> 1);
            H(self + 0xC54, i * 2) = H(self + 0xC54, i * 2) + step;
        }
        for (i = 0; i != 5; i = (uint16_t)(i + 1)) {
            uint8_t *r = self + i * 0x14;
            uint32_t o;
            for (o = 0xC66; o <= 0xC6A; o += 2) {
                H(r, o) = H(r, o) + H(r, 0xC6C);
                if (H(r, o) > 0x167) H(r, o) = H(r, o) - 0x168;
            }
        }
        ang = W(self, 0xC3C);
        F(self, 0xC20) = COS_T[ang] * K(0x6938);
        F(self, 0xC28) = SIN_T[ang] * K(0x6938);
    }
    if (B(self, 0xC4) != 0) {
        scroll_uv((uint8_t *)W(MGR, 0x1E8) + B(self, 0x48) * 0x9C, it, 0x60);
        H(self, 0x4E) = H(self, 0x4E) + 0xC0;
        func_80077A48(self, 1);
    }
    switch (B(self, 0xC4)) {
    case 0:
        H(self, 0x4C) = H(self, 0x4C) + func_80004C18(-1, 1);
        if ((int16_t)H(self, 0x4C) < -5) H(self, 0x4C) = (uint16_t)-5;
        else if ((int16_t)H(self, 0x4C) > 5) H(self, 0x4C) = 5;
        break;
    case 1:
        H(self, 0x4C) = H(self, 0x4C) + 1;
        if ((int16_t)H(self, 0x4C) > 0x12) H(self, 0x4C) = 0x12;
        break;
    case 3:
        H(self, 0x4C) = H(self, 0x4C) - 1;
        if ((int16_t)H(self, 0x4C) < -5) H(self, 0x4C) = (uint16_t)-5;
        break;
    }
    H(self, 0x4A) = H(self, 0x4A) + H(self, 0x4C);
    if ((int16_t)H(self, 0x4A) > 0x167) H(self, 0x4A) = H(self, 0x4A) - 0x168;
    else if ((int16_t)H(self, 0x4A) < 0) H(self, 0x4A) = H(self, 0x4A) + 0x168;

    for (p = 0; p < NPLAYERS; p = (uint16_t)(p + 1)) {
        uint8_t *pb = MGR + p * 0xB400;
        uint8_t *rec = self + p * 0xC;
        if (W(pb + 0x10000, -0x4758) == 0) continue;
        if (W(rec, 0x50) != 0) {
            uint32_t tm;
            H(rec, 0x54) = H(rec, 0x54) + 1;
            if (B(self, 0xC4) == 3 || B(self, 0xC4) == 0) H(rec, 0x54) = 0x1F4;
            tm = H(rec, 0x54);
            if (tm <= 0x167) {
                float ang = F(rec, 0x58) + K(0x693C);
                F(rec, 0x58) = ang;
                if (ang >= K(0x6940)) F(rec, 0x58) = ang - K(0x6940);
                tm = H(rec, 0x54);
                if (tm <= 0x3B) {
                    copy3(v48, self + 0xC08);
                } else {
                    float f = ((float)tm - K(0x6944)) / K(0x6948), s;
                    int32_t ai = (int32_t)((tm - 0x3C) * 6) % 0x168;
                    uint32_t off = ((uint32_t)ai << 2) & 0x3FFF8;
                    s = f * K(0x694C);
                    v48[2] = fmadds(s, *(const float *)((const uint8_t *)SIN_T + off), F(self, 0xC10));
                    v48[0] = fmadds(s, *(const float *)((const uint8_t *)COS_T + off), F(self, 0xC08));
                    v48[1] = fmadds(f, K(0x6950), F(self, 0xC0C));
                }
                func_8004378C(pb + 0x520, v48, F(rec, 0x58));
            } else if (tm <= 0x1F3) {
                copy3(v48, (const void *)0x800F6898u);
                func_8004378C(pb + 0x520, v48, K(0x6954));
            } else {
                float far = K(0x6954);
                uint32_t k;
                for (k = 0; k < 15; k++) W(targets, k * 4) = W(0x800F68A4u, k * 4);
                for (k = 0; k != 5; k = (uint8_t)(k + 1)) {
                    float d = K(0x6958);
                    uint32_t m;
                    for (m = 0; m < B(pb + 0x10000, -0x474E); m = (uint8_t)(m + 1)) {
                        uint8_t *q = (uint8_t *)W(MGR + 0x10000 - 0x474C + p * 0xB400, m * 4);
                        copy3(other, q + 0x10000 - 0x4D00);
                        d = dist2(v48, other, targets + k * 3);
                    }
                    if (d > K(0x695C)) {
                        float e = dist2(v48, (float *)(self + 0xC08), targets + k * 3);
                        if (e > far) {
                            far = e;
                            copy3(best, targets + k * 3);
                        }
                    }
                }
                if (far == K(0x6954)) copy3(best, targets);
                func_80043814(pb + 0x520, best);
                W(rec, 0x50) = 0;
            }
        } else if (B(self, 0xC4) == 2) {
            uint8_t *q = pb + 0x10000;
            float d2, r, outer, inner;
            v48[0] = F(q, -0x47E0) - F(self, 0xC08);
            v48[1] = F(q, -0x47DC) - F(self, 0xC0C);
            v48[2] = F(q, -0x47D8) - F(self, 0xC10);
            d2 = fmadds(v48[0], v48[0], v48[2] * v48[2]);
            if (v48[1] < K(0x6954)) {
                r = K(0x6960);
            } else {
                if (v48[1] > K(0x6950)) v48[1] = K(0x6950);
                r = v48[1] * K(0x694C) / K(0x6950) + K(0x6960);
            }
            outer = (r + K(0x6964)) * (r + K(0x6964));
            inner = r * r;
            if (d2 < outer && d2 > inner) {
                float k = K(0x6968) / d2;
                v48[2] = v48[2] * k;
                v48[0] = v48[0] * k;
                v48[1] = v48[1] * k;
                func_80043620(pb + 0x520, v48);
            } else if (d2 < inner) {
                W(rec, 0x50) = 1;
                func_80043658(pb + 0x520);
                F(rec, 0x58) = K(0x6954);
                if (v48[1] < K(0x696C)) H(rec, 0x54) = 0;
                else H(rec, 0x54) = (int)(v48[1] * K(0x6948) / K(0x6950)) + 0x3C;
            }
        }
    }

    switch (B(self, 0xC4)) {
    case 0:
        W(self, 0x80) = W(self, 0x80) + 1;
        if (W(self, 0x80) != W(self, 0x84)) break;
        W(self, 0x80) = 0;
        B(self, 0xC4) = 1;
        if (B(self, 0xA0) == 0xC7) B(self, 0xA0) = func_8002B2E8(CAM, self + 0x88, self + 0x88, 1, 0);
        if (B(self, 0xA1) == 0xC7) B(self, 0xA1) = func_8002B2E8(CAM, self + 0x94, self + 0x94, 1, 0);
        {
            int r = func_80004C18(TICKS_PER_SEC, TICKS_PER_SEC * 2);
            W(self, 0xA4) = 1;
            H(self, 0xA2) = r;
        }
        func_8007B7F4(snd, BANK, 0xB);
        func_8007C274(self + 0xAC, snd);
        func_8007C2F0(snd);
        func_8007B7F4(snd, BANK, 4);
        func_8007C274(self + 0xB4, snd);
        func_8007C2F0(snd);
        func_8007B7F4(snd, BANK, 3);
        func_8007C274(self + 0xBC, snd);
        func_8007C2F0(snd);
        break;
    case 1: {
        uint32_t k;
        W(self, 0x80) = W(self, 0x80) + 1;
        if (W(self, 0x80) != 0xB4) break;
        B(self, 0xC4) = 2;
        W(self, 0xC40) = 0;
        W(self, 0x80) = 0;
        W(self, 0xC3C) = 0;
        k = (uint16_t)func_80004C18(0, B((uint8_t *)W(MGR, 0x4F4), 0x1C48) - 1);
        func_80079E4C(self + 0xCC, (uint8_t *)W(MGR, 0x4F4) + k * 0x2D4);
        func_8007A30C(self + 0xCC, 0, (float *)(self + 0xC38), (float *)(self + 0xC08), (float *)(self + 0xC2C));
        func_8004DFCC((uint8_t *)W(MGR + 0x30000, -0x2778), 0x14, 0, K(0x6954), 0, 0, 0, 0);
        break;
    }
    case 2: {
        uint32_t s;
        if (func_8007A3D8(self + 0xCC, (float *)(self + 0xC38), (float *)(self + 0xC08), (float *)(self + 0xC2C), K(0x6970)) == 0) {
            W(self, 0x80) = 0;
            B(self, 0xC4) = 3;
        }
        if (!(H(self, 0xA2) & 0x8000)) {
            H(self, 0xA2) = H(self, 0xA2) - 1;
            if (H(self, 0xA2) == 0) {
                uint8_t *cam = CAM;
                func_8002AB00(cam, (uint16_t)func_80004C18(TICKS_PER_SEC * 2, TICKS_PER_SEC * 3), 3, K(0x6974));
                H(self, 0xA2) = func_80004C18(TICKS_PER_SEC * 2, TICKS_PER_SEC * 4);
            }
        }
        s = H(self, 0xA8);
        if ((float)(int16_t)s == K(0x6954)) {
            func_8007B7F4(snd, BANK, 0xC);
            func_8007C2F0(snd);
            H(self, 0xA8) = TICKS_PER_SEC * 6;
        } else {
            H(self, 0xA8) = s - 1;
        }
        break;
    }
    case 3:
        W(self, 0x80) = W(self, 0x80) + 1;
        if (W(self, 0x80) != 0x3C) break;
        W(self, 0x80) = 0;
        B(self, 0xC4) = 0;
        W(self, 0x84) = func_80004C18(0x960, 0xBB8);
        func_8002B37C(CAM, B(self, 0xA0));
        func_8002B37C(CAM, B(self, 0xA1));
        W(self, 0xA4) = 0;
        B(self, 0xA1) = 0xC7;
        B(self, 0xA0) = 0xC7;
        func_8007B9D4(BANK, self + 0xAC);
        func_8007B9D4(BANK, self + 0xB4);
        func_8007B9D4(BANK, self + 0xBC);
        H(self, 0xA8) = 0;
        H(self, 0xA2) = 0xFFFF;
        break;
    }
}
}
