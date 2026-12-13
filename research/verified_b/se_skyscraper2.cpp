// SpecialEvents/SE_Skyscraper (part 2): swing platform render (0x80076A08) and the event update (0x80076DCC). During the
// event a window-cleaning gondola follows a path (this+0x18, progress this+0xB6C, position this+0xB54); every 15 ticks
// while it is over the street a platform falls from it (probed against the ground, spawned through 0x8007672C). When the
// path ends the scenery fades out and the event resets; the two lifts cycle their animation with a pause at the top.
#include <stdint.h>
extern "C" {

void func_800B1F58(uint8_t *list, uint8_t *geo, uint32_t alpha);       // PSR_SetObjectAlpha
void func_800B8B68(uint8_t *list, uint8_t *geo);                        // submit the model
void func_80076880(uint8_t *self);                                      // update the swing platforms
void func_80076950(uint8_t *self);                                      // retire the swing platforms
void func_800773C8(float *out, uint8_t *self, float *tmp, float t);     // gondola drop offset
void func_8007672C(uint8_t *self, float *pos, float *ground);           // spawn a falling platform
int func_8002B2E8(uint8_t *camera, uint8_t *pos, uint8_t *target, uint32_t a, uint32_t b);
void func_8002B37C(uint8_t *camera, uint32_t id);
void func_8007A30C(uint8_t *path, uint32_t node, float *prog, float *pos, float *dir);
int func_8007A3D8(uint8_t *path, float *prog, float *pos, float *dir, float speed);
void func_80082874(void *dst, int c, uint32_t n);                       // memset
void func_800045B8(float *m, float *rot, float scale);
void func_80003E88(uint8_t *out, uint8_t *m);
int func_80079900(uint8_t *tris, float *pos, float *ground, float *normal, float *dist);   // MISC_GetShadowGroundPoint
void func_800AE684(uint8_t *ctx, uint8_t *anim, uint32_t frame);
void func_8007B7F4(uint8_t *snd, uint32_t bank, uint32_t id);
void func_8007C2F0(uint8_t *snd);

#define MGR (*(uint8_t **)0x801A5B44u)
#define B(p, o) (*(uint8_t *)((uint8_t *)(p) + (o)))
#define H(p, o) (*(uint16_t *)((uint8_t *)(p) + (o)))
#define W(p, o) (*(uint32_t *)((uint8_t *)(p) + (o)))
#define F(p, o) (*(float *)((uint8_t *)(p) + (o)))
#define K(a) (*(const float *)(0x800F0000u + (a)))
#define D(a) (*(const double *)(0x800F0000u + (a)))
#define GEOLIST (MGR + 0x1E0)
#define CAM ((uint8_t *)W(MGR + 0x30000, -0x2788))
#define BANK W(MGR + 0x30000, -0x276C)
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

// platform record e = this + i * 0xC8: geometry copy at +0xBBC, +0xC58 active, +0xC5C falling, +0xC60 step, +0xC64/+0xC70
// start / end position, +0xC7C angle, +0xC80 scale
void func_80076A08(uint8_t *self, uint32_t i) {
    uint8_t *e = self + i * 0xC8, *g = e + 0xBBC;
    float tmp[3];
    uint32_t step;
    if (W(e, 0xC58) == 0) return;
    if (W(e, 0xC5C) != 0) {
        uint32_t half = TICKS_PER_SEC >> 1, c = B(e, 0xC60);
        if (c < half)
            func_800B1F58(GEOLIST, g, (uint8_t)(int)((float)(half - c) * K(0x6788) / (float)TICKS_PER_SEC));
        func_800B8B68(GEOLIST, g);
        return;
    }
    step = B(e, 0xC60);
    if (step <= 6) {
        float a = (float)step / K(0x6760), b, x, y, z, s, cs, sn;
        uint32_t ang;
        F(g, 0x4C) = K(0x6764);
        F(g, 0x10) = K(0x6764);
        F(g, 0x24) = K(0x6764);
        F(g, 0x38) = K(0x6764);
        F(g, 0x3C) = K(0x6768);
        F(g, 0x14) = K(0x6768);
        F(g, 0x18) = K(0x6768);
        F(g, 0x1C) = K(0x6768);
        F(g, 0x20) = K(0x6768);
        F(g, 0x28) = K(0x6768);
        F(g, 0x2C) = K(0x6768);
        F(g, 0x30) = K(0x6768);
        F(g, 0x34) = K(0x6768);
        b = K(0x6764) - a;
        x = fmadds(F(e, 0xC64), b, F(e, 0xC70) * a);
        z = fmadds(F(e, 0xC6C), b, F(e, 0xC78) * a);
        y = fmadds(F(e, 0xC68), b, F(e, 0xC74) * a);
        F(g, 0x40) = x;
        F(g, 0x48) = z;
        F(g, 0x44) = y;
        tmp[0] = x;
        tmp[1] = y;
        tmp[2] = z;
        ang = H(e, 0xC7C);
        cs = COS_T[ang] * K(0x676C);
        sn = SIN_T[ang] * K(0x676C);
        s = F((uint8_t *)W(e, 0xBBC), 0x2C) * F(e, 0xC80);
        sn = sn * s;
        cs = cs * s;
        F(g, 0x10) = cs;
        F(g, 0x38) = cs;
        F(g, 0x30) = -sn;
        F(g, 0x18) = sn;
        if (B(e, 0xC60) <= 1) F(g, 0x24) = s * fmadds((float)B(e, 0xC60), K(0x6770), K(0x6774));
        else F(g, 0x24) = s * K(0x6778);
    } else {
        float t, k, s, cs, sn, h;
        uint32_t ang;
        F(g, 0x3C) = K(0x6768);
        F(g, 0x10) = K(0x6764);
        F(g, 0x14) = K(0x6768);
        F(g, 0x18) = K(0x6768);
        F(g, 0x1C) = K(0x6768);
        F(g, 0x20) = K(0x6768);
        F(g, 0x24) = K(0x6764);
        F(g, 0x28) = K(0x6768);
        F(g, 0x2C) = K(0x6768);
        F(g, 0x30) = K(0x6768);
        F(g, 0x34) = K(0x6768);
        F(g, 0x38) = K(0x6764);
        F(g, 0x40) = F(e, 0xC70);
        F(g, 0x44) = F(e, 0xC74);
        F(g, 0x4C) = K(0x6764);
        F(g, 0x48) = F(e, 0xC78);
        ang = H(e, 0xC7C);
        t = ((float)step - K(0x677C)) / K(0x6780);
        k = fmadds(t, K(0x6784), K(0x676C));
        s = F((uint8_t *)W(e, 0xBBC), 0x2C) * F(e, 0xC80);
        cs = COS_T[ang] * s;
        sn = SIN_T[ang] * s;
        h = fmadds(K(0x6764) - t, K(0x677C), K(0x6764));
        sn = sn * k;
        cs = cs * k;
        F(g, 0x10) = cs;
        F(g, 0x24) = s * h;
        F(g, 0x30) = -sn;
        F(g, 0x38) = cs;
        F(g, 0x18) = sn;
    }
    func_800B8B68(GEOLIST, g);
}

void func_80076DCC(uint8_t *self) {
    float buf8[4], rot[3], ground[3], drop[3], probe[3], pos[3], gnd[3], dist[4];
    uint32_t i, n;
    uint8_t *a;
    if (W(MGR + 0x30000, -0x2764)) W(self, 0xB98) = W(self, 0xB98) + 1;
    func_80076880(self);
    switch (B(self, 0xB96)) {
    case 0:
        if (W(self, 0xB98) == 0) break;
        W(self, 0xB98) = W(self, 0xB98) - 1;
        if (W(self, 0xB98) != 0) break;
        B(self, 0xB96) = 1;
        H(self, 0xB94) = 0;
        if (B(self, 0xBB8) == 0xC7) B(self, 0xBB8) = func_8002B2E8(CAM, self + 0xBA0, self + 0xBA0, 1, 0);
        if (B(self, 0xBB9) == 0xC7) B(self, 0xBB9) = func_8002B2E8(CAM, self + 0xBAC, self + 0xBAC, 1, 0);
        break;
    case 1:
        B(self, 0xB96) = 2;
        W(self, 0xB98) = 0;
        F(self, 0xC) = K(0x678C);
        func_8007A30C(self + 0x18, 0, (float *)(self + 0xB6C), (float *)(self + 0xB54), (float *)(self + 0xB60));
        break;
    case 2:
        W(self, 0xB98) = W(self, 0xB98) + 1;
        if (func_8007A3D8(self + 0x18, (float *)(self + 0xB6C), (float *)(self + 0xB54), (float *)(self + 0xB60), K(0x6790)) == 0) {
            B(self, 0xB96) = 4;
            W(self, 0xB98) = TICKS_PER_SEC + 3;
            func_80076950(self);
            func_8002B37C(CAM, B(self, 0xBB8));
            func_8002B37C(CAM, B(self, 0xBB9));
            B(self, 0xBB9) = 0xC7;
            B(self, 0xBB8) = 0xC7;
        }
        break;
    case 4:
        W(self, 0xB98) = W(self, 0xB98) - 1;
        if (W(self, 0xB98) == 0) {
            uint8_t *vt = (uint8_t *)W(self, 0);
            W(self, 0xB9C) = 0;
            ((void (*)(uint8_t *))W(vt, 0x1C))(self + (int16_t)H(vt, 0x18));   // virtual Reset()
        }
        break;
    }
    if (B(self, 0xB96) == 2) {
        float s;
        F(self, 0xC) = (float)((double)F(self, 0xC) + D(0x6798));
        func_80082874(rot, 0, 0xC);
        s = (K(0x67A0) - F(self, 0xB5C)) / K(0x67A4);
        rot[1] = F(self, 0xC);
        rot[0] = s;
        rot[2] = s;
        copy3(buf8, rot);
        copy3(rot, buf8);
        func_800045B8((float *)(self + 0xB70), rot, F(self, 8));
        func_80003E88((uint8_t *)W(MGR, 0x1E8) + B(self, 4) * 0x9C + 0x10, self + 0xB70);
        if ((double)F(self, 0xB6C) > D(0x67A8) && (double)F(self, 0xB6C) < D(0x67B0)) {
            uint32_t t = W(self, 0xB98), r = t % 15;
            if (r == 0 && t != 0x177) {
                func_800773C8(drop, self, buf8, K(0x67B8));
                probe[0] = F(self, 0xB54) + drop[0];
                probe[1] = F(self, 0xB58) + drop[1];
                probe[2] = F(self, 0xB5C) + drop[2];
                if (func_80079900((uint8_t *)W(MGR + 0x30000, -0x2784) + 0x2228, probe, ground, rot, dist)) {
                    if (W(self, 0xB98) - 0x168 <= 0x1D) ground[1] = K(0x678C);
                    copy3(pos, probe);
                    copy3(gnd, ground);
                    func_8007672C(self, pos, gnd);
                    H(self, 0xB94) = H(self, 0xB94) + 0x17;
                    if (H(self, 0xB94) > 0x167) H(self, 0xB94) = r;
                }
            }
        }
    }
    if (B(self, 0xB96) == 4) {
        uint32_t alpha = (int)((float)W(self, 0xB98) * K(0x67C8) / (float)TICKS_PER_SEC);
        for (i = 0; i != 6; i = (uint8_t)(i + 1))
            func_800B1F58(GEOLIST, (uint8_t *)W(MGR, 0x1E8) + B(self + 0x10, i) * 0x9C, (uint8_t)alpha);
    }
    a = (uint8_t *)W(self, 0x1E94);
    for (i = 0; i != W(self, 0x1E8C); i = (uint8_t)(i + 1)) {
        uint32_t f;
        func_800AE684((uint8_t *)W(MGR + 0x30000, -0x2784) + 0x201C, a, W(self + 0x1EA0, i * 4));
        if (W(self + 0x1EA0, i * 4) == W(a, 8) - 2) B(self + 0x1EA8, i) = 0;
        f = W(self + 0x1EA0, i * 4);
        if (f == W(a, 8) - 1) {
            B(self + 0x1EA8, i) = B(self + 0x1EA8, i) + 1;
            if (B(self + 0x1EA8, i) == B(self + 0x1EAA, i)) {
                W(self + 0x1EA0, i * 4) = W(a, 4);
                B(self + 0x1EAA, i) = 0x3C;
            }
        } else {
            W(self + 0x1EA0, i * 4) = f + 1;
        }
        a += 0x20;
    }
    for (i = 0; i != 2; i = (uint8_t)(i + 1)) {
        n = W(self + 0x1EA0, i * 4);
        if ((int32_t)n == 0xF) {
            func_8007B7F4((uint8_t *)buf8, BANK, 0x10);
            func_8007C2F0((uint8_t *)buf8);
        } else if ((int32_t)n == 0x4B) {
            func_8007B7F4((uint8_t *)buf8, BANK, 0x11);
            func_8007C2F0((uint8_t *)buf8);
        }
    }
}
}
