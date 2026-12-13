// CSfx::CreateEffect(unsigned int type, Vec3 *pos, float scale, unsigned char player, PSR_MATRIX *mat, unsigned char alt,
// void *data) (0x8004DFCC, CreateEffect__4CsfxUiP5Vec3FfUcP10PSR_MATRIXUcPv). One case per effect type builds either a
// particle burst (start records of 0x1C bytes at L+0x7C0: pos, size, colour set by 0x800BA620; motion records of 0x34 bytes
// at L+8) handed to the particle system (0x800BAAA4, count added to this+0x64), or a geometry instance (descriptor at
// L+0x758, transform at L+0x76C) handed to 0x800BAE58 (count added to this+0x68). The stack frame is modelled as L with
// the original offsets so the structures keep their layout.
#include <stdint.h>
extern "C" {

void func_80082874(void *dst, int c, uint32_t n);                       // memset
int func_800825F8(char *out, const char *fmt, ...);                     // sprintf
float func_80004B70(void);                                              // DUN_frand
int func_80004C18(int lo, int hi);                                      // DUN_RandomNumber
uint8_t *func_800B6C24(uint8_t *list, const char *name);                // PSR_ReturnIndependentShaderFromID
int func_800B6CC8(uint8_t *list, const char *name);                     // PSR_ReturnGeometryFromID
uint32_t func_800B42A4(uint8_t *shader, uint8_t *list);                 // shader width
uint32_t func_800B425C(uint8_t *shader, uint8_t *list);                 // shader height
void func_800BA620(uint8_t *rec, uint32_t r, uint32_t g, uint32_t b, uint32_t a, uint32_t u, uint32_t v);
int func_800BAAA4(uint32_t type, uint8_t *shader, uint8_t *list, uint32_t n, uint8_t *starts, uint8_t *motion, uint32_t w, uint32_t h);
int func_800BAE58(uint32_t type, int geo, uint8_t *list, uint8_t *xform, uint8_t *desc, uint32_t flags);
void func_800B1F58(uint8_t *list, uint8_t *geo, uint32_t alpha);       // PSR_SetObjectAlpha

#define MGR (*(uint8_t **)0x801A5B44u)
#define SHADERS (MGR + 0xC0)
#define GEOS (MGR + 0xF0)
#define K(off) (*(const float *)(0x800F0000u + (off)))
#define STR(off) ((const char *)(0x800F0000u + (off)))
#define B(p, o) (*(uint8_t *)((uint8_t *)(p) + (o)))
#define W(p, o) (*(uint32_t *)((uint8_t *)(p) + (o)))
#define F(p, o) (*(float *)((uint8_t *)(p) + (o)))
#define LB(o) B(L, o)
#define LW(o) W(L, o)
#define LF(o) F(L, o)
#define ST(i) (L + 0x7C0 + (i) * 0x1C)
#define MV(i) (L + 8 + (i) * 0x34)

static inline void copy3(uint8_t *d, const void *s) {
    W(d, 0) = W(s, 0);
    W(d, 4) = W(s, 4);
    W(d, 8) = W(s, 8);
}

void func_800037F8(float *v);                                          // MATHS_VectorNormalise
void func_800038C0(float *out, float *a, float *b);                     // MATHS_VectorCrossProduct
float func_80004294(float *v);                                          // MATHS_GetXZAngleOfVec
void func_80003AEC(uint8_t *m, float *dir);                             // MATHS_SetMatrixToFace2
float func_80004BE0(void);                                              // signed random float
float func_800037C0(float *v);                                          // MATHS_VectorMagnitude
void func_80003A0C(uint8_t *m, float *dir);                             // MATHS_SetMatrixToFace
void func_80003C20(uint8_t *m, float *dir);                             // MATHS_SetMatrixToFace2FromX
void func_80003D54(uint8_t *m, float *dir);                             // MATHS_SetMatrixToFace2FromY
int func_800B6DAC(uint32_t kind, const uint8_t *cfg, uint32_t n, uint8_t *starts, uint8_t *motion, uint32_t w, uint32_t h);
int func_80079900(uint8_t *tris, float *pos, float *ground, float *normal, float *dist);   // MISC_GetShadowGroundPoint
float func_800813EC(float x);                                           // cosf
float func_800814EC(float x);                                           // sinf

#define SIN_T ((const float *)0x800FB660u)   // 360 entries, one per degree
#define COS_T ((const float *)0x800FBC00u)

static inline void unit_matrix(uint8_t *L) {
    LF(0x76C) = K(0x4E44);
    LF(0x770) = K(0x4E58);
    LF(0x774) = K(0x4E58);
    LF(0x778) = K(0x4E58);
    LF(0x77C) = K(0x4E58);
    LF(0x780) = K(0x4E44);
    LF(0x784) = K(0x4E58);
    LF(0x788) = K(0x4E58);
    LF(0x78C) = K(0x4E58);
    LF(0x790) = K(0x4E58);
    LF(0x794) = K(0x4E44);
}

static inline void copy40(uint8_t *d, const void *s) {
    int k;
    for (k = 0; k < 0x40; k += 4) W(d, k) = W(s, k);
}

static inline float fmadds(float a, float b, float c) {  // a * b + c, single rounding (as GCC fused it)
    float r;
    __asm__("fmadds %0,%1,%2,%3" : "=f"(r) : "f"(a), "f"(b), "f"(c));
    return r;
}

static inline float fmsubs(float a, float b, float c) {  // a * b - c, single rounding
    float r;
    __asm__("fmsubs %0,%1,%2,%3" : "=f"(r) : "f"(a), "f"(b), "f"(c));
    return r;
}

static inline uint8_t *entity(uint32_t idx) {
    return (uint8_t *)(W(MGR + 0x30000, -0x2784) + idx * 0x1BB0 + 0x22AC);
}

void CreateEffect__4CsfxUiP5Vec3FfUcP10PSR_MATRIXUcPv(uint8_t *self, uint32_t type, float *pos, float scale, uint32_t player,
                                                       uint8_t *mat, uint32_t alt, uint8_t *data) {
    alignas(8) uint8_t L[0xC80];
    uint8_t *sh = 0;
    uint32_t w = 0, h = 0, n = 0;
    int geo = 0;
    uint32_t c = player;
    uint8_t *list = 0, *xf = L + 0x76C, *desc = L + 0x758;

    func_80082874(L + 0x7C0, 0, 0x3F0);
    switch (type) {
    case 0:
        sh = func_800B6C24(SHADERS, alt ? STR(0x4BC4) : STR(0x4BBC));
        w = (uint16_t)func_800B42A4(sh, SHADERS);
        h = (uint16_t)func_800B425C(sh, SHADERS);
        copy3(ST(0), pos);
        F(ST(0), 0xC) = scale * K(0x4E38);
        func_800BA620(ST(0), 0x7F, 0x7F, 0x7F, c * 127, 0, 0);
        B(MV(0), 0x18) = 5;
        F(MV(0), 0x20) = scale;
        B(MV(0), 0x1A) = c;
        n = 1;
        goto particles;
    case 1:
    case 2:
    case 3: {
        int k, cnt;
        float size = K(0x4E40);
        if (type == 1) sh = func_800B6C24(SHADERS, alt ? STR(0x4BD4) : STR(0x4BCC));
        else if (type == 2) sh = func_800B6C24(SHADERS, alt ? STR(0x4BE4) : STR(0x4BDC));
        else {
            sh = func_800B6C24(SHADERS, STR(0x4BEC));
            size = K(0x4E4C);
        }
        w = (uint16_t)func_800B42A4(sh, SHADERS);
        h = (uint16_t)func_800B425C(sh, SHADERS);
        cnt = (int)(scale * K(0x4E3C));
        for (k = 0; k < cnt; k++) {
            float r;
            copy3(ST(k), pos);
            F(ST(k), 0xC) = size;
            func_800BA620(ST(k), 0x7F, 0x7F, 0x7F, 0x7F, 0, 0);
            B(MV(k), 0x18) = 0x19;
            r = func_80004B70();
            F(MV(k), 0xC) = r + r - K(0x4E44);
            r = func_80004B70();
            F(MV(k), 0x10) = r + K(0x4E48);
            r = func_80004B70();
            F(MV(k), 0x14) = r + r - K(0x4E44);
        }
        n = 4;
        goto particles;
    }
    case 4: {
        uint8_t *slot = self + 0xC0;
        uint8_t *ent = 0;
        uint32_t idx;
        float y;
        if (slot[c] != 0x63) return;
        geo = func_800B6CC8(GEOS, (c & 1) ? STR(0x4BFC) : STR(0x4BF4));
        idx = B(MGR + c * 0xB400 + 0x10000, -0x7334);
        slot[c] = idx;
        if (idx != 0x63) ent = entity(idx);
        if (!ent) return;
        if (B(ent, 0x1BA4) != 3 && B(ent, 0x1BA4) != 6) return;
        copy3(L + 0xBB0, ent + 0x1B6C);
        LF(0x79C) = LF(0xBB0);
        y = LF(0xBB4) - (float)(int)(int8_t)B(W(ent, 0x1B94), 0x7D);
        LF(0x7A0) = y;
        LF(0xBB4) = y;
        LF(0x798) = K(0x4E58);
        LF(0x770) = K(0x4E58);
        LF(0x774) = K(0x4E58);
        LF(0x778) = K(0x4E58);
        LF(0x77C) = K(0x4E58);
        LF(0x784) = K(0x4E58);
        LF(0x788) = K(0x4E58);
        LF(0x78C) = K(0x4E58);
        LF(0x790) = K(0x4E58);
        LF(0x7A4) = LF(0xBB8);
        LF(0x7A8) = K(0x4E44);
        LF(0x76C) = (float)B(W(ent, 0x1B94), 0x7C) / K(0x4E68);
        LF(0x780) = (float)B(W(ent, 0x1B94), 0x7C) / K(0x4E68);
        LF(0x794) = (float)B(W(ent, 0x1B94), 0x7C) / K(0x4E68);
        B(self + 0xC4, c) = 0x1F;
        LB(0x765) = 0x1E;
        LB(0x766) = c;
        LB(0x764) = 0x1F;
        goto instance;
    }
    case 5: {
        uint32_t *busy = (uint32_t *)(self + 0xD8);
        int k, i;
        if (busy[c] != 0) return;
        busy[c] = 1;
        sh = func_800B6C24(SHADERS, STR(0x4C04));
        w = (uint16_t)func_800B42A4(sh, SHADERS);
        h = (uint16_t)func_800B425C(sh, SHADERS);
        for (k = 0; k < 3; k++) {
            for (i = 0; i < 0x24; i++) {
                F(ST(i), 0) = K(0x4E58);
                F(ST(i), 4) = K(0x4E58);
                F(ST(i), 8) = K(0x4E58);
                F(ST(i), 0xC) = K(0x4E6C);
                func_800BA620(ST(i), 0, 0, 0, 0, 0, 0);
                W(MV(i), 0x1C) = 0;
                B(MV(i), 0x18) = k * 0x24 + i;
                B(MV(i), 0x1A) = c;
                F(MV(i), 0xC) = K(0x4E58);
                F(MV(i), 0x10) = func_80004B70() / K(0x4E70);
                F(MV(i), 0x14) = K(0x4E58);
            }
            W(self, 0x64) += func_800BAAA4(type, sh, SHADERS, 0x24, ST(0), MV(0), (w / 5) & 0xFFFF, (h / 5) & 0xFFFF);
        }
        return;
    }
    case 6: {
        uint8_t *cnt = self + 4;
        if (cnt[c] == 6) cnt[c] = 0;
        cnt[c] = cnt[c] + 1;
        func_800825F8((char *)L + 0xBC0, STR(0x4C0C), (uint8_t)cnt[c] + (c & 1) * 6);
        geo = func_800B6CC8(GEOS, (char *)L + 0xBC0);
        func_800B1F58(GEOS, (uint8_t *)W(MGR, 0xF8) + geo * 0x9C, 0x3F);
        copy3(L + 0xBD0, STR(0x4C14));
        copy3(L + 0x7AC, L + 0xBD0);
        LF(0x798) = K(0x4E58);
        LF(0x79C) = pos[0];
        LF(0x7A0) = pos[1];
        LF(0x7A4) = pos[2];
        LF(0x7A8) = K(0x4E44);
        LF(0x794) = K(0x4E74);
        LF(0x770) = K(0x4E58);
        LF(0x774) = K(0x4E58);
        LF(0x778) = K(0x4E58);
        LF(0x77C) = K(0x4E58);
        LF(0x784) = K(0x4E58);
        LF(0x788) = K(0x4E58);
        LF(0x78C) = K(0x4E58);
        LF(0x790) = K(0x4E58);
        LF(0x76C) = K(0x4E74);
        LF(0x780) = K(0x4E74);
        LB(0x764) = 0;
        LB(0x765) = 0x19;
        LB(0x766) = 0;
        W(self, 0x68) += func_800BAE58(6, geo, GEOS, L + 0x76C, L + 0x758, 0);
        LB(0x766) = 1;
        goto instance;
    }
    case 7: {
        float sz;
        int k;
        if (self[0] == 4) self[0] = 0;
        if (self[1] == 3) self[1] = 0;
        if (scale > K(0x4E78)) {
            self[0] = self[0] + 1;
            func_800825F8((char *)L + 0xBC0, STR(0x4C20), (uint8_t)self[0]);
            func_80082874(L + 0xBD0, 0, 0xC);
            sz = K(0x4E7C);
        } else {
            self[1] = self[1] + 1;
            func_800825F8((char *)L + 0xBC0, STR(0x4C20), (uint8_t)self[1] + 4);
            func_80082874(L + 0xBD0, 0, 0xC);
            sz = K(0x4E80);
        }
        LF(0xBD4) = scale;
        LF(0xBD0) = sz;
        LF(0xBD8) = sz;
        copy3(L + 0x758, L + 0xBD0);
        geo = func_800B6CC8(GEOS, (char *)L + 0xBC0);
        LB(0x764) = alt;
        for (k = 0; k < 0x40; k += 4) W(L + 0x76C, k) = W(mat, k);
        LF(0x7AC) = F(mat, 0);
        LF(0x7B0) = F(mat, 0x14);
        LF(0x7B4) = F(mat, 0x28);
        LF(0x758) = LF(0x758) * LF(0x75C);
        xf = mat;
        goto instance;
    }
    case 8: {
        const uint8_t *names = (const uint8_t *)0x801826A8u;
        list = MGR + c * 0x30 + 0x120;
        if (names[alt * 5] == 0) return;
        if (B(MGR + c * 0xB400 + 0x10000, -0x475D) == 9) return;
        if (alt == 6) return;
        geo = func_800B6CC8(list, (const char *)names + alt * 5);
        LB(0x764) = 0xC;
        LB(0x766) = c;
        xf = mat;
        goto instance_list;
    }
    case 9: {
        uint8_t *cam = (uint8_t *)W(MGR + 0x30000, -0x2788);
        uint32_t t;
        int i;
        LF(0xBC0) = F(cam, 0x2F8) - F(data, 0x168);
        LF(0xBC4) = F((uint8_t *)W(MGR + 0x30000, -0x2788), 0x2FC) - F(data, 0x16C);
        LF(0xBC8) = F((uint8_t *)W(MGR + 0x30000, -0x2788), 0x300) - F(data, 0x170);
        func_800038C0((float *)(L + 0xBD0), (float *)(L + 0xBC0), (float *)(data + 0x174));
        func_800037F8((float *)(L + 0xBD0));
        t = B(data, 0x19D);
        if (t == 1 || t == 3) {
            sh = func_800B6C24(SHADERS, t == 1 ? STR(0x4C28) : STR(0x4C04));
            w = (uint16_t)func_800B42A4(sh, SHADERS);
            h = (uint16_t)func_800B425C(sh, SHADERS);
            for (i = 0; i < 0x24; i++) {
                F(ST(i), 4) = K(0x4E84);
                F(ST(i), 0xC) = K(0x4E88);
                func_800BA620(ST(i), 0x7F, 0x7F, 0x7F, 0x7F, 0, 0);
                copy3(MV(i) + 0xC, L + 0xBD0);
                F(MV(i), 0xC) = F(MV(i), 0xC) + (func_80004B70() - K(0x4E8C));
                F(MV(i), 0x10) = F(MV(i), 0x10) + (func_80004B70() - K(0x4E8C));
                F(MV(i), 0x14) = F(MV(i), 0x14) + (func_80004B70() - K(0x4E8C));
                F(MV(i), 0) = func_80004B70();
                F(MV(i), 4) = fmadds(func_80004B70(), K(0x4E90), K(0x4E94));
                if (scale == K(0x4E44)) F(MV(i), 8) = K(0x4E44);
                else F(MV(i), 8) = scale * (func_80004B70() + K(0x4E90));
                copy3(MV(i) + 0x28, data + 0x168);
                B(MV(i), 0x18) = func_80004C18(0, 2);
                W(MV(i), 0x24) = (uint32_t)data;
            }
            n = 0x24;
        } else if (t == 6) {
            sh = func_800B6C24(SHADERS, STR(0x4C04));
            w = (uint16_t)func_800B42A4(sh, SHADERS);
            h = (uint16_t)func_800B425C(sh, SHADERS);
            for (i = 0; i < 0x20; i++) {
                float s;
                F(ST(i), 4) = K(0x4E84);
                F(ST(i), 0xC) = K(0x4E88);
                func_800BA620(ST(i), 0x7F, 0x7F, 0x7F, 0x7F, 0, 0);
                B(MV(i), 0x18) = alt;
                B(MV(i), 0x1A) = c;
                s = scale * K(0x4E98);
                F(MV(i), 0) = func_80004B70();
                F(MV(i), 0xC) = s * (func_80004B70() - K(0x4E8C));
                F(MV(i), 0x10) = s * (func_80004B70() - K(0x4E8C));
                F(MV(i), 0x14) = s * (func_80004B70() - K(0x4E8C));
                B(MV(i), 0x1B) = 0;
                W(MV(i), 0x24) = (uint32_t)data;
            }
            n = 0x20;
        } else if (t == 0 || t == 7) {
            sh = func_800B6C24(SHADERS, STR(0x4C04));
            w = (uint16_t)func_800B42A4(sh, SHADERS);
            h = (uint16_t)func_800B425C(sh, SHADERS);
            for (i = 0; i < 0x24; i++) {
                F(ST(i), 4) = K(0x4E84);
                F(ST(i), 0xC) = K(0x4E88);
                func_800BA620(ST(i), 0x7F, 0x7F, 0x7F, 0x7F, 0, 0);
                F(MV(i), 0x28) = K(0x4E44);
                F(MV(i), 0x2C) = K(0x4E44);
                if (B(W(MGR, 0x518), 0x5BD) == (t == 0 ? 0 : 0xC)) {
                    F(MV(i), 0x28) = t == 0 ? K(0x4E48) : K(0x4EA0);
                    F(MV(i), 0x2C) = t == 0 ? K(0x4E9C) : K(0x4EA4);
                    F(MV(i), 0x30) = K(0x4E58);
                }
                W(MV(i), 0x1C) = 0;
                B(MV(i), 0x18) = 0;
                B(MV(i), 0x19) = func_80004C18(1, t == 0 ? 0x1E : 0x3C);
                W(MV(i), 0x24) = (uint32_t)data;
            }
            n = 0x24;
        } else if (t == 2) {
            sh = func_800B6C24(SHADERS, STR(0x4C04));
            w = (uint16_t)func_800B42A4(sh, SHADERS);
            h = (uint16_t)func_800B425C(sh, SHADERS);
            for (i = 0; i < 0x20; i++) {
                F(ST(i), 4) = K(0x4E84);
                F(ST(i), 0xC) = K(0x4E88);
                func_800BA620(ST(i), 0x7F, 0x7F, 0x7F, 0x7F, 0, 0);
                W(MV(i), 0x1C) = 0;
                B(MV(i), 0x18) = i;
                W(MV(i), 0x24) = (uint32_t)data;
            }
            n = 0x20;
        } else {
            return;
        }
        w = (w / 5) & 0xFFFF;
        h = (h / 5) & 0xFFFF;
        goto particles;
    }
    case 10: {
        int k, i;
        uint32_t hraw;
        sh = func_800B6C24(SHADERS, STR(0x4C30));
        w = (uint16_t)func_800B42A4(sh, SHADERS) >> 2;
        hraw = func_800B425C(sh, SHADERS);
        h = (hraw >> 2) & 0x3FFF;
        copy3(L + 0xBC0, STR(0x4C38));
        copy3(L + 0xBD0, STR(0x4C44));
        LF(0xBD0) = LF(0xBD0) / (float)0x48;
        for (k = 0; k < 2; k++) {
            for (i = 0; i < 0x24; i++) {
                F(ST(i), 0) = fmadds(func_80004B70(), K(0x4E8C), LF(0xBC0));
                F(ST(i), 4) = fmadds(func_80004B70(), K(0x4E8C), LF(0xBC4));
                F(ST(i), 8) = fmadds(func_80004B70(), K(0x4E8C), LF(0xBC8));
                W(ST(i), 0xC) = *(const uint32_t *)(0x800F4E4Cu);
                func_800BA620(ST(k), 0x7F, 0x7F, 0x7F, 0x7F, 0, 0);
                LF(0xBC0) = LF(0xBC0) + LF(0xBD0);
                F(MV(i), 0x10) = fmsubs(func_80004B70(), K(0x4EA8), K(0x4EAC));
                F(MV(i), 0x14) = K(0x4EB0);
                B(MV(i), 0x19) = 0;
                B(MV(i), 0x1B) = func_80004C18(0, 0xF);
            }
            W(self, 0x64) += func_800BAAA4(type, sh, SHADERS, 0x24, ST(0), MV(0), w & 0xFFFF, h & 0xFFFF);
        }
        return;
    }
    case 11: {
        const uint8_t *tbl = (const uint8_t *)0x8018271Fu;
        const float *sinT = (const float *)0x800FB660u, *cosT = (const float *)0x800FBC00u;
        uint32_t cnt = data[0], base = B(W(MGR, 0x518), 0x5BD) * 0x65;
        uint32_t j = 0;
        if (cnt >= tbl[base]) return;
        copy3(L + 0xBC0, pos);
        if (LF(0xBC0) < K(0x4E9C)) {
            LF(0xBE8) = K(0x4E58);
            LF(0xBE0) = K(0x4E44);
            LF(0xBE4) = K(0x4E58);
        } else if (LF(0xBC4) < K(0x4E9C)) {
            LF(0xBE8) = K(0x4E58);
            LF(0xBE4) = K(0x4E44);
            LF(0xBE0) = K(0x4E58);
        } else {
            LF(0xBE4) = K(0x4E58);
            LF(0xBE8) = K(0x4E44);
            LF(0xBE0) = K(0x4E58);
        }
        func_800038C0((float *)(L + 0xBD0), (float *)(L + 0xBC0), (float *)(L + 0xBE0));
        func_800038C0((float *)(L + 0xBE0), (float *)(L + 0xBC0), (float *)(L + 0xBD0));
        LB(0x764) = 0;
        LB(0x765) = 0x3C;
        if (tbl[1 + cnt + base] == 0) return;
        do {
            uint32_t a, b;
            float cb, ca_sb, sa_sb, x, y, z;
            j++;
            func_800825F8((char *)L + 0xC00, STR(0x4C50), (const char *)tbl + 0x15 + base + cnt * 4, j);
            geo = func_800B6CC8(MGR + 0x1E0, (char *)L + 0xC00);
            a = (uint16_t)func_80004C18(0, 0x167);
            b = func_80004C18(0, 0x4F);
            b = ((b << 2) & 0x3FFFC) >> 2;
            ca_sb = cosT[a] * sinT[b];
            cb = cosT[b];
            sa_sb = sinT[a] * sinT[b];
            x = fmadds(LF(0xBC0), cb, LF(0xBD0) * ca_sb);
            y = fmadds(LF(0xBC4), cb, LF(0xBD4) * ca_sb);
            z = fmadds(LF(0xBC8), cb, LF(0xBD8) * ca_sb);
            LF(0xBF0) = LF(0xBE0) * sa_sb;
            LF(0xBF4) = LF(0xBE4) * sa_sb;
            LF(0xBF8) = LF(0xBE8) * sa_sb;
            LF(0x758) = x + LF(0xBF0);
            LF(0x75C) = y + LF(0xBF4);
            LF(0x760) = z + LF(0xBF8);
            LF(0x758) = LF(0x758) * fmadds(func_80004B70(), K(0x4EA0), K(0x4E8C));
            LF(0x75C) = LF(0x75C) * fmadds(func_80004B70(), K(0x4EA0), K(0x4E8C));
            LF(0x760) = LF(0x760) * fmadds(func_80004B70(), K(0x4EA0), K(0x4E8C));
            W(self, 0x68) += func_800BAE58(type, geo, MGR + 0x1E0, mat, L + 0x758, 0);
        } while (j != tbl[1 + cnt + base]);
        return;
    }
    case 12: {
        uint8_t *pl;
        int i;
        if (B(MGR + c * 0xB400 + 0x10000, -0x475D) == 9) {
            CreateEffect__4CsfxUiP5Vec3FfUcP10PSR_MATRIXUcPv(self, 0x20, 0, K(0x4E58), c, 0, 0, 0);
            return;
        }
        B(self + 0x78, c) = 0x3A;
        pl = MGR + c * 0xB400 + 0x10000;
        copy3(L + 0xBC0, (uint8_t *)W(MGR + 0x30000, -0x2788) + 0x2F8);
        LF(0xBC0) = LF(0xBC0) - F(pl, -0x47EC);
        LF(0xBC4) = LF(0xBC4) - F(pl, -0x47E8);
        LF(0xBC8) = LF(0xBC8) - F(pl, -0x47E4);
        func_800037F8((float *)(L + 0xBC0));
        LF(0xBC0) = LF(0xBC0) * K(0x4EA0);
        LF(0xBC4) = LF(0xBC4) * K(0x4EA0);
        LF(0xBC8) = LF(0xBC8) * K(0x4EA0);
        sh = func_800B6C24(SHADERS, STR(0x4C58));
        w = (uint16_t)func_800B42A4(sh, SHADERS);
        h = (uint16_t)func_800B425C(sh, SHADERS);
        for (i = 0; i < 0xF; i++) {
            F(ST(i), 0) = K(0x4E58);
            F(ST(i), 4) = K(0x4EB4);
            F(ST(i), 8) = K(0x4E58);
            F(ST(i), 0xC) = K(0x4E58);
            func_800BA620(ST(i), 0x7F, 0x7F, 0x7F, 0x7F, 0, 0);
            B(MV(i), 0x1A) = c;
            B(MV(i), 0x19) = 0;
            B(MV(i), 0x1B) = func_80004C18(0, 9);
            B(MV(i), 0x18) = i + 1;
            copy3(MV(i) + 0xC, L + 0xBC0);
            F(MV(i), 0xC) = F(MV(i), 0xC) + fmsubs(func_80004B70(), K(0x4E3C), K(0x4EB8));
            F(MV(i), 0x10) = F(MV(i), 0x10) + fmsubs(func_80004B70(), K(0x4E3C), K(0x4EB8));
            F(MV(i), 0x14) = F(MV(i), 0x14) + fmsubs(func_80004B70(), K(0x4E3C), K(0x4EB8));
        }
        n = 0xF;
        goto particles;
    }
    case 13: {
        int i;
        sh = func_800B6C24(SHADERS, STR(0x4C7C));
        w = (uint16_t)func_800B42A4(sh, SHADERS);
        h = (uint16_t)func_800B425C(sh, SHADERS);
        for (i = 0; i <= 0x23; i++) {
            F(ST(i), 4) = K(0x4EC8);
            F(ST(i), 0xC) = K(0x4E58);
            func_800BA620(ST(i), 0x7F, 0x7F, 0x7F, 0, 0, 0);
            W(MV(i), 0x1C) = 0;
            B(MV(i), 0x18) = i;
            B(MV(i), 0x19) = 0;
            B(MV(i), 0x1B) = 0;
        }
        W(self, 0x64) += func_800BAAA4(type, sh, SHADERS, 0x24, ST(0), MV(0), w, h);
        for (i = 0; i <= 0xF; i++) {
            if (i <= 7) {
                F(ST(i), 0) = fmadds(func_80004B70(), K(0x4ECC), K(0x4ED0));
                F(ST(i), 4) = fmadds(func_80004B70(), K(0x4ED4), K(0x4E44));
                F(ST(i), 8) = K(0x4ED8);
            } else {
                F(ST(i), 0) = fmadds(func_80004B70(), K(0x4ECC), K(0x4ED0));
                F(ST(i), 4) = K(0x4EDC);
                F(ST(i), 8) = func_80004B70() * K(0x4EE0);
            }
            F(ST(i), 0xC) = K(0x4E58);
            func_800BA620(ST(i), 0x7F, 0x7F, 0x7F, 0, 0, 0);
            W(MV(i), 0x1C) = 0;
            B(MV(i), 0x18) = i + i;
            B(MV(i), 0x19) = 0;
            B(MV(i), 0x1B) = 1;
        }
        n = 0x10;
        goto particles;
    }
    case 41: {
        uint8_t *pl = MGR + c * 0xB400 + 0x10000;
        uint8_t *cam;
        uint32_t a, a2, j;
        geo = func_800B6CC8(GEOS, STR(0x4C60));
        LF(0x7B0) = K(0x4EBC);
        LF(0x7B4) = K(0x4E74);
        LF(0x7AC) = K(0x4E44);
        LB(0x765) = 0x78;
        LF(0x758) = K(0x4EC0);
        LB(0x767) = 0;
        LB(0x764) = 0;
        LB(0x766) = c;
        copy3(L + 0xBC0, pl - 0x47EC);
        cam = (uint8_t *)W(MGR + 0x30000, -0x2788);
        LF(0xBC0) = LF(0xBC0) - F(cam, 0x2F8);
        LF(0xBC4) = LF(0xBC4) - F((uint8_t *)W(MGR + 0x30000, -0x2788), 0x2FC);
        LF(0xBC8) = LF(0xBC8) - F((uint8_t *)W(MGR + 0x30000, -0x2788), 0x300);
        a = (uint16_t)(int)func_80004294((float *)(L + 0xBC0));
        a2 = (uint16_t)(a + 0xB4);
        for (j = 0; j != 0x14; j = (uint16_t)(j + 1)) {
            uint32_t ang = (uint16_t)(j * 0x12);
            uint8_t *p2;
            LF(0x76C) = K(0x4E44);
            LF(0x770) = K(0x4E58);
            LF(0x774) = K(0x4E58);
            LF(0x778) = K(0x4E58);
            LF(0x77C) = K(0x4E58);
            LF(0x780) = K(0x4E44);
            LF(0x784) = K(0x4E58);
            LF(0x788) = K(0x4E58);
            LF(0x78C) = K(0x4E58);
            LF(0x790) = K(0x4E58);
            LF(0x794) = K(0x4E44);
            LF(0x798) = K(0x4E58);
            p2 = MGR + c * 0xB400 + 0x10000;
            LF(0x79C) = F(p2, -0x47EC);
            LF(0x7A0) = F(p2, -0x47E8);
            LF(0x7A4) = F(p2, -0x47E4);
            LF(0x7A8) = K(0x4E44);
            *(uint16_t *)(L + 0x768) = ang;
            if (ang >= a && ang < a2) LF(0x75C) = K(0x4E44);
            else LF(0x75C) = K(0x4E58);
            W(self, 0x68) += func_800BAE58(type, geo, GEOS, L + 0x76C, L + 0x758, 0);
        }
        return;
    }
    case 42: {
        uint8_t *pl = MGR + c * 0xB400 + 0x10000;
        geo = func_800B6CC8(GEOS, STR(0x4C68));
        LF(0x798) = K(0x4E58);
        LF(0x76C) = K(0x4E44);
        LF(0x770) = K(0x4E58);
        LF(0x774) = K(0x4E58);
        LF(0x778) = K(0x4E58);
        LF(0x77C) = K(0x4E58);
        LF(0x780) = K(0x4E44);
        LF(0x784) = K(0x4E58);
        LF(0x788) = K(0x4E58);
        LF(0x78C) = K(0x4E58);
        LF(0x790) = K(0x4E58);
        LF(0x794) = K(0x4E44);
        LF(0x79C) = F(pl, -0x4B0C);
        LF(0x7A8) = K(0x4E44);
        LF(0x7A4) = F(pl, -0x4B04);
        LF(0x7A0) = F(pl, -0x4B08) - F(pl, -0x4B10) * K(0x4EC4);
        copy3(L + 0xBC0, STR(0x4C70));
        func_80003AEC(L + 0x76C, (float *)(L + 0xBC0));
        LF(0x76C) = LF(0x76C) * K(0x4E90);
        LF(0x770) = LF(0x770) * K(0x4E90);
        LF(0x774) = LF(0x774) * K(0x4E90);
        LF(0x77C) = LF(0x77C) * K(0x4E90);
        LF(0x780) = LF(0x780) * K(0x4E90);
        LF(0x784) = LF(0x784) * K(0x4E90);
        LF(0x78C) = LF(0x78C) * K(0x4E90);
        LF(0x790) = LF(0x790) * K(0x4E90);
        LF(0x794) = LF(0x794) * K(0x4E90);
        LB(0x765) = 0xA;
        LF(0x7AC) = K(0x4E44);
        LB(0x764) = 0;
        goto instance;
    }
    case 14:
    case 33: {
        uint8_t *pb = MGR + c * 0xB400;
        uint32_t mode, k;
        if (type == 14) {
            uint32_t idx = B(pb + 0x10520, -0x4C7D);
            if (W(pb + 0x10520, -0x4C20) & 0x40) {
                mode = 4;
                LF(0xC40) = *(const float *)(0x80182C40u + idx * 4);
                LF(0xC44) = LF(0xC40);
            } else {
                uint32_t t;
                LF(0xC40) = *(const float *)(0x80182C6Cu + idx * 8);
                LF(0xC44) = *(const float *)(0x80182C70u + idx * 8);
                t = B(0x8017D468u + idx * 0xD8, 0xD2);
                if (t == 0) mode = 2;
                else if (t == 1 || t == 2) mode = 1;
                else if (t == 3) mode = 3;
                else return;
            }
            for (k = 0; k < 0x40; k += 4) W(L + 0x76C, k) = W(W(pb + 0x520, 0x129C), k);
            {
                float sx = LF(0xC40), sy = LF(0xC44) / K(0x4EE4);
                LF(0x784) = LF(0x784) * sy;
                LF(0x76C) = LF(0x76C) * sx;
                LF(0x770) = LF(0x770) * sx;
                LF(0x794) = LF(0x794) * sx;
                LF(0x774) = LF(0x774) * sx;
                LF(0x77C) = LF(0x77C) * sy;
                LF(0x780) = LF(0x780) * sy;
                LF(0x78C) = LF(0x78C) * sx;
                LF(0x790) = LF(0x790) * sx;
            }
            if (alt == 0) {
                LF(0x758) = K(0x4E58);
                LF(0x75C) = K(0x4E58);
            } else {
                float v = F(pb + 0x10520, -0x5030);
                v = v + v;
                LF(0x758) = v;
                LF(0x75C) = v / K(0x4EE4);
            }
            LF(0x7A0) = LF(0x7A0) + LF(0x758);
            LB(0x767) = 0;
            LB(0x764) = 0;
            LB(0x766) = c;
            W(self + 0x88, c * 4) = 1;
            func_800825F8((char *)L + 0xBC0, STR(0x4C84), mode);
        } else {
            uint32_t t = B(0x8017D468u + B(pb + 0x10000, -0x475D) * 0xD8, 0xD2), st;
            if (t == 0) mode = 2;
            else if (t == 1 || t == 2) mode = 1;
            else if (t == 3) mode = 3;
            else return;
            LF(0x7AC) = K(0x4E44);
            LB(0x766) = c;
            for (k = 0; k < 0x40; k += 4) W(L + 0x76C, k) = W(W(pb, 0x17BC), k);
            st = B(MGR + c * 0xB400 + 0x10000, -0x475D);
            if (st == 7 || st == 0xA) {
                const double d = *(const double *)0x800F4EE8u;
                LF(0x7AC) = K(0x4EF0);
                LF(0x76C) = (float)(LF(0x76C) * d);
                LF(0x770) = (float)(LF(0x770) * d);
                LF(0x774) = (float)(LF(0x774) * d);
                LF(0x77C) = (float)(LF(0x77C) * d);
                LF(0x780) = (float)(LF(0x780) * d);
                LF(0x784) = (float)(LF(0x784) * d);
                LF(0x78C) = (float)(LF(0x78C) * d);
                LF(0x790) = (float)(LF(0x790) * d);
                LF(0x794) = (float)(LF(0x794) * d);
            }
            W(self + 0x88, c * 4) = 1;
            func_800825F8((char *)L + 0xBC0, STR(0x4C8C), mode);
        }
        geo = func_800B6CC8(MGR + 0x1E0, (char *)L + 0xBC0);
        list = MGR + 0x1E0;
        goto instance_list;
    }
    case 15: {
        uint32_t j;
        func_80082874(L + 0xBD0, 0, 0xC);
        LF(0xBD0) = func_80004B70() + K(0x4E8C);
        LF(0xBD4) = K(0x4E44);
        LF(0xBD8) = func_80004B70() + K(0x4E8C);
        copy3(L + 0xBC0, L + 0xBD0);
        for (j = 1; j != 6; j = (uint8_t)(j + 1)) {
            float x, z;
            func_800825F8((char *)L + 0xBE0, STR(0x4C94), j);
            geo = func_800B6CC8(MGR + 0x1E0, (char *)L + 0xBE0);
            z = LF(0xBC8);
            x = LF(0xBC0);
            LF(0xBD8) = fmadds(x, K(0x4EF8), z * K(0x4EF4));
            LF(0xBD0) = fmsubs(x, K(0x4EF4), z * K(0x4EF8));
            LF(0xBD4) = func_80004B70() + K(0x4E44);
            copy3(L + 0xBC0, L + 0xBD0);
            copy3(L + 0x758, L + 0xBD0);
            LB(0x764) = 0;
            LB(0x765) = 0x3C;
            LF(0x79C) = pos[0];
            LF(0x7A0) = pos[1];
            LF(0x7A4) = pos[2];
            LF(0x76C) = K(0x4E44);
            LF(0x770) = K(0x4E58);
            LF(0x774) = K(0x4E58);
            LF(0x778) = K(0x4E58);
            LF(0x77C) = K(0x4E58);
            LF(0x780) = K(0x4E44);
            LF(0x784) = K(0x4E58);
            LF(0x788) = K(0x4E58);
            LF(0x78C) = K(0x4E58);
            LF(0x790) = K(0x4E58);
            LF(0x794) = K(0x4E44);
            LF(0x798) = K(0x4E58);
            LF(0x7A8) = K(0x4E44);
            W(self, 0x68) += func_800BAE58(type, geo, MGR + 0x1E0, L + 0x76C, L + 0x758, 0);
        }
        return;
    }
    case 16:
        LB(0x765) = 0x19;
        LB(0x764) = 0;
        LF(0x798) = K(0x4E58);
        LF(0x79C) = pos[0];
        LF(0x7A0) = pos[1];
        LF(0x7A4) = pos[2];
        LF(0x7A8) = K(0x4E44);
        LF(0x76C) = K(0x4E44);
        LF(0x770) = K(0x4E58);
        LF(0x774) = K(0x4E58);
        LF(0x778) = K(0x4E58);
        LF(0x77C) = K(0x4E58);
        LF(0x780) = K(0x4E44);
        LF(0x784) = K(0x4E58);
        LF(0x788) = K(0x4E58);
        LF(0x78C) = K(0x4E58);
        LF(0x790) = K(0x4E58);
        LF(0x794) = K(0x4E44);
        geo = func_800B6CC8(GEOS, STR(0x4C9C));
        goto instance;
    case 17: {
        uint8_t *pb = MGR + c * 0xB400;
        uint8_t *m;
        float s;
        int k;
        F((uint8_t *)W(MGR + 0x30000, -0x2778) + 0xA0, c * 8) = K(0x4E44);
        F((uint8_t *)W(MGR + 0x30000, -0x2778) + 0xA4, c * 8) = K(0x4E58);
        s = F(pb + 0x10000, -0x4B10) * K(0x4EF0);
        m = (uint8_t *)W(pb, 0x17BC);
        func_80082874(L + 0xBC0, 0, 0x40);
        LF(0xBFC) = K(0x4E44);
        LF(0xBC0) = s;
        LF(0xBD4) = s;
        LF(0xBE8) = s;
        for (k = 0; k < 0x40; k += 4) W(L + 0x76C, k) = W(L + 0xBC0, k);
        LF(0x79C) = F(m, 0x30);
        LF(0x7A0) = F(m, 0x34) + s;
        LF(0x7B0) = s;
        LF(0x7A4) = F(m, 0x38);
        LB(0x766) = c;
        LB(0x764) = 0;
        geo = func_800B6CC8(GEOS, STR(0x4CA4));
        W(self, 0x68) += func_800BAE58(type, geo, GEOS, L + 0x76C, L + 0x758, 0);
        geo = func_800B6CC8(GEOS, STR(0x4CAC));
        goto instance;
    }
    case 18: {
        int i;
        sh = func_800B6C24(SHADERS, STR(0x4CB4));
        w = (uint16_t)func_800B42A4(sh, SHADERS);
        h = (uint16_t)func_800B425C(sh, SHADERS);
        for (i = 0; i <= 2; i++) {
            F(ST(i), 4) = K(0x4EC8);
            F(ST(i), 0xC) = K(0x4E88);
            func_800BA620(ST(i), 0x7F, 0x7F, 0x7F, 0x7F, 0, 0);
            B(MV(i), 0x18) = i;
            B(MV(i), 0x19) = i * 10;
            B(MV(i), 0x1A) = c;
            B(MV(i), 0x1B) = 0;
            W(MV(i), 0x1C) = 0;
        }
        W(self, 0x64) += func_800BAAA4(type, sh, SHADERS, 3, ST(0), MV(0), w >> 1, h);
        sh = func_800B6C24(SHADERS, STR(0x4CBC));
        w = (uint16_t)func_800B42A4(sh, SHADERS);
        h = (uint16_t)func_800B425C(sh, SHADERS);
        for (i = 0; i <= 0x23; i++) {
            F(ST(i), 4) = K(0x4EFC);
            F(ST(i), 0xC) = K(0x4E4C);
            func_800BA620(ST(i), 0x7F, 0x7F, 0x7F, 0x7F, 0, 0);
            W(MV(i), 0x1C) = 1;
            B(MV(i), 0x1A) = c;
            B(MV(i), 0x18) = (int)((float)i * K(0x4F00)) + 1;
        }
        n = 0x24;
        goto particles;
    }
    case 19:
        geo = func_800B6CC8(MGR + 0x1E0, (const char *)data);
        copy3(L + 0xBC0, STR(0x4CC4));
        LB(0x764) = 0;
        LF(0x798) = K(0x4E58);
        LF(0x79C) = LF(0xBC0);
        LF(0x7A0) = LF(0xBC4);
        LF(0x7A4) = LF(0xBC8);
        LF(0x7A8) = K(0x4E44);
        LB(0x767) = alt;
        LB(0x765) = 0x3C;
        LF(0x76C) = K(0x4E44);
        LF(0x770) = K(0x4E58);
        LF(0x774) = K(0x4E58);
        LF(0x778) = K(0x4E58);
        LF(0x77C) = K(0x4E58);
        LF(0x780) = K(0x4E44);
        LF(0x784) = K(0x4E58);
        LF(0x788) = K(0x4E58);
        LF(0x78C) = K(0x4E58);
        LF(0x790) = K(0x4E58);
        LF(0x794) = K(0x4E44);
        list = MGR + 0x1E0;
        goto instance_list;
    case 20: {
        uint8_t *obj = (uint8_t *)W(MGR + 0x30000, -0x2780);
        uint32_t i;
        sh = func_800B6C24(SHADERS, STR(0x4CD0));
        w = (uint16_t)func_800B42A4(sh, SHADERS);
        h = (uint16_t)func_800B425C(sh, SHADERS);
        for (i = 0; i <= 0x23; i++) {
            float r = func_80004B70();
            uint32_t a;
            F(MV(i), 0x20) = fmadds(r, K(0x4EE4), K(0x4F14) - (float)i * K(0x4F0C) / K(0x4F10));
            B(MV(i), 0x18) = func_80004C18(0, 0x9F);
            B(MV(i), 0x19) = i * 5;
            B(MV(i), 0x1B) = func_80004C18(0, 0x1F);
            a = B(MV(i), 0x19) * 2 + W(obj, 0xC3C);
            if (a > 0x168) a -= 0x168;
            func_800BA620(ST(i), 0x7F, 0x7F, 0x7F, 0x7F, 0, 0);
            F(ST(i), 0) = fmadds(F(MV(i), 0x20), COS_T[a], F(obj, 0xC08));
            F(ST(i), 4) = F(obj, 0xC0C);
            F(ST(i), 0xC) = fmadds(F(MV(i), 0x20), SIN_T[a], F(obj, 0xC08));   // sic: lands in the size field, Z stays 0
        }
        n = 0x24;
        w >>= 2;
        h >>= 2;
        goto particles;
    }
    case 21: {
        uint32_t k;
        for (k = 0; k != 2; k = (uint8_t)(k + 1)) {
            geo = func_800B6CC8(MGR + 0x1E0, STR(0x4CD8));
            *(uint16_t *)(L + 0x768) = 0;
            LB(0x767) = 0;
            LB(0x764) = func_80004C18(k * 0x5A, (k + 1) * 0x5A);
            LB(0x765) = func_80004C18(0, 1);
            LF(0x758) = fmadds(func_80004B70(), K(0x4EE4), K(0x4E44));
            LF(0x75C) = fmadds(func_80004B70(), K(0x4EE4), K(0x4E44));
            LF(0x760) = fmadds(func_80004B70(), K(0x4EE4), K(0x4E44));
            func_800037F8((float *)(L + 0x758));
            LF(0x7AC) = fmadds(func_80004B70(), K(0x4EE4), K(0x4F18));
            LF(0x7B4) = K(0x4E74);
            copy40(L + 0xBC0, STR(0x4CE0));
            copy40(L + 0x76C, L + 0xBC0);
            W(self, 0x68) += func_800BAE58(type, geo, MGR + 0x1E0, L + 0x76C, L + 0x758, 0);
        }
        for (k = 0; k != 2; k = (uint8_t)(k + 1)) {
            float a = k == 0 ? K(0x4F1C) : K(0x4E58), b = k == 0 ? K(0x4E58) : K(0x4F1C);
            geo = func_800B6CC8(MGR + 0x1E0, STR(0x4CD8));
            *(uint16_t *)(L + 0x768) = 0;
            LB(0x764) = 0x32;
            LB(0x767) = 1;
            LF(0x758) = fmadds(func_80004B70(), K(0x4EE4), K(0x4E44));
            LF(0x75C) = fmadds(func_80004B70(), K(0x4EE4), K(0x4E44));
            LF(0x760) = fmadds(func_80004B70(), K(0x4EE4), K(0x4E44));
            func_800037F8((float *)(L + 0x758));
            func_80082874(L + 0xBC0, 0, 0x40);
            LF(0xBF0) = a;
            LF(0xBF4) = K(0x4F20);
            LF(0xBF8) = b;
            LF(0xBC0) = K(0x4E44);
            LF(0xBD4) = K(0x4E44);
            LF(0xBE8) = K(0x4E44);
            LF(0xBFC) = K(0x4E44);
            copy40(L + 0x76C, L + 0xBC0);
            W(self, 0x68) += func_800BAE58(type, geo, MGR + 0x1E0, L + 0x76C, L + 0x758, 0);
        }
        return;
    }
    case 22: {
        uint32_t i, pass;
        copy3(L + 0xBC0, STR(0x4C70));
        for (pass = 0; pass < 2; pass++) {
            sh = func_800B6C24(SHADERS, pass == 0 ? STR(0x4BCC) : STR(0x4BDC));
            w = (uint16_t)func_800B42A4(sh, SHADERS);
            h = (uint16_t)func_800B425C(sh, SHADERS);
            for (i = 0; i <= 2; i++) {
                B(MV(i), 0x1B) = 0;
                B(MV(i), 0x1A) = c;
                B(MV(i), 0x18) = i * 0x1E;
                F(MV(i), 0) = func_80004B70() - K(0x4E8C);
                F(MV(i), 4) = K(0x4E74);
                F(MV(i), 8) = func_80004B70() - K(0x4E8C);
                func_800037F8((float *)MV(i));
                F(MV(i), 4) = func_80004B70() * K(0x4F24);
                func_800038C0((float *)(MV(i) + 0x28), (float *)MV(i), (float *)(L + 0xBC0));
                func_800037F8((float *)(MV(i) + 0x28));
                W(MV(i), 0x1C) = (i == 0) == (pass == 0);
                F(ST(i), 4) = K(0x4EB4);
                F(ST(i), 0xC) = K(0x4E40);
                func_800BA620(ST(i), 0x7F, 0x7F, 0x7F, 0x7F, 0, 0);
            }
            W(self, 0x64) += func_800BAAA4(type, sh, SHADERS, 3, ST(0), MV(0), w, h);
        }
        geo = func_800B6CC8(GEOS, STR(0x4D20));
        LB(0x765) = 4;
        LF(0x798) = K(0x4E58);
        LF(0x79C) = pos[0];
        LF(0x7A0) = pos[1];
        LF(0x7A4) = pos[2];
        LF(0x7A8) = K(0x4E44);
        LB(0x766) = c;
        *(uint16_t *)(L + 0x768) = 0;
        LB(0x767) = 0;
        unit_matrix(L);
        W(self, 0x68) += func_800BAE58(type, geo, GEOS, L + 0x76C, L + 0x758, 0);
        geo = func_800B6CC8(GEOS, STR(0x4D28));
        LB(0x765) = 1;
        LB(0x766) = c;
        LB(0x767) = 0;
        *(uint16_t *)(L + 0x768) = 0;
        goto instance;
    }
    case 35: {
        float a;
        geo = func_800B6CC8(MGR + 0x1E0, (const char *)data);
        func_80082874(L + 0xBC0, 0, 0xC);
        a = scale / K(0x4F04);
        copy3(L + 0x7AC, pos);
        LF(0x798) = K(0x4E58);
        LF(0x79C) = LF(0xBC0);
        LF(0x7A0) = LF(0xBC4);
        LF(0x7A4) = LF(0xBC8);
        LF(0x7A8) = K(0x4E44);
        unit_matrix(L);
        a = a * K(0x4F08);
        LF(0x758) = func_800813EC(a);
        LF(0x75C) = func_800814EC(a);
        LB(0x764) = 0;
        *(uint16_t *)(L + 0x768) = alt;
        LB(0x765) = 0xBE - c;
        list = MGR + 0x1E0;
        goto instance_list;
    }
    case 23: {
        uint8_t *obj = (uint8_t *)W(MGR + 0x30000, -0x2780);
        uint32_t i;
        sh = func_800B6C24(SHADERS, STR(0x4D30));
        w = (uint16_t)func_800B42A4(sh, SHADERS);
        h = (uint16_t)func_800B425C(sh, SHADERS);
        for (i = 0; i <= 0x23; i++) {
            F(ST(i), 0) = fmadds(func_80004B70(), K(0x4F20), F(obj, 0x1C08));
            F(ST(i), 4) = K(0x4F0C);
            F(ST(i), 8) = fmadds(func_80004BE0(), K(0x4F0C), F(obj, 0x1C10));
            F(ST(i), 0xC) = K(0x4F28);
            func_800BA620(ST(i), 0x7F, 0x7F, 0x7F, 0x7F, 0, 0);
            F(MV(i), 0) = F(ST(i), 0);
            F(MV(i), 4) = F(ST(i), 4);
            F(MV(i), 8) = F(ST(i), 8);
            F(MV(i), 0x20) = func_80004B70() * K(0x4EE4);
            B(MV(i), 0x18) = func_80004C18(0, 0x40);
            B(MV(i), 0x19) = func_80004C18(0, 0xFF);
            B(MV(i), 0x1B) = func_80004C18(0, 3);
        }
        n = 0x24;
        w >>= 1;
        h >>= 1;
        goto particles;
    }
    case 24:
        sh = func_800B6C24(SHADERS, STR(0x4CD0));
        w = (uint16_t)func_800B42A4(sh, SHADERS);
        h = (uint16_t)func_800B425C(sh, SHADERS);
        LF(0x7CC) = K(0x4E58);
        LF(0x7C4) = K(0x4E84);
        LF(0x7C0) = K(0x4E58);
        LF(0x7C8) = K(0x4E58);
        func_800BA620(ST(0), 0x7F, 0x7F, 0x7F, 0x7F, 0, 0);
        B(MV(0), 0x1B) = 0;
        B(MV(0), 0x18) = 3;
        n = 1;
        w >>= 2;
        h >>= 2;
        goto particles;
    case 25: {
        uint32_t i;
        for (i = 0; i <= 7; i++) {
            uint32_t fade = 0x7F - i * 16, a = i == 0 ? 0x40 : 0x20 - i * 2;
            F(ST(i), 0) = K(0x4E58);
            F(ST(i), 4) = K(0x4E58);
            F(ST(i), 8) = K(0x4E58);
            F(ST(i), 0xC) = K(0x4F2C);
            B(MV(i), 0x1A) = c;
            F(MV(i), 0x20) = K(0x4E58);
            if (!(c & 1)) func_800BA620(ST(i), fade, fade, 0x7F, a, 0, 0);
            else func_800BA620(ST(i), fade, 0x7F, fade, a, 0, 0);
        }
        W(self, 0x64) += func_800B6DAC(0x19, (const uint8_t *)0x801A5E00u + (c & 1) * 0xC, 8, ST(0), MV(0), 0x80, 0x80);
        return;
    }
    case 26: {
        uint8_t *cnt = self + 4, *pl;
        uint32_t k;
        float s, ns;
        for (k = 0; k < B(MGR + 0x30000, -0x278C); k = (uint8_t)(k + 1))
            if (cnt[k] == 0xE) cnt[k] = 0;
        cnt[c] = cnt[c] + 1;
        func_800825F8((char *)L + 0xBC0, STR(0x4D38), (uint8_t)cnt[c] + (c & 1) * 15);
        geo = func_800B6CC8(MGR + 0x1E0, (char *)L + 0xBC0);
        func_800B1F58(MGR + 0x1E0, (uint8_t *)W(MGR, 0x1E8) + geo * 0x9C, 0x3F);
        if (!func_80079900((uint8_t *)W(MGR + 0x30000, -0x2784) + 0x2228, pos, (float *)(L + 0xBD0), (float *)(L + 0xBE0),
                           (float *)(L + 0xC30)))
            return;
        pl = MGR + c * 0xB400 + 0x10000;
        copy3(L + 0xC20, pl - 0x47F8);
        s = F(pl, -0x4B10) * K(0x4F24);
        LF(0xC20) = -LF(0xC20);
        LF(0xC24) = -LF(0xC24);
        LF(0xC28) = -LF(0xC28);
        func_800038C0((float *)(L + 0xC10), (float *)(L + 0xC20), (float *)(L + 0xBE0));
        func_800038C0((float *)(L + 0xBF0), (float *)(L + 0xC10), (float *)(L + 0xBE0));
        func_800037F8((float *)(L + 0xC10));
        func_800037F8((float *)(L + 0xBF0));
        ns = -s;
        LF(0x7A0) = pos[1] - K(0x4E3C);
        LF(0x76C) = LF(0xBF0) * s;
        LF(0x770) = LF(0xBF4) * s;
        LF(0x774) = LF(0xBF8) * s;
        LF(0x77C) = LF(0xBE0) * s;
        LF(0x780) = LF(0xBE4) * s;
        LF(0x784) = LF(0xBE8) * s;
        LF(0x78C) = LF(0xC10) * ns;
        LF(0x790) = LF(0xC14) * ns;
        LF(0x794) = LF(0xC18) * ns;
        LB(0x765) = 0x7D;
        LF(0x798) = K(0x4E58);
        LF(0x79C) = pos[0];
        LF(0x7A4) = pos[2];
        LF(0x7A8) = K(0x4E44);
        LF(0x778) = K(0x4E58);
        LF(0x788) = K(0x4E58);
        LB(0x764) = 0;
        LB(0x766) = 0;
        list = MGR + 0x1E0;
        goto instance_list;
    }
    case 27: {
        uint32_t k, i;
        sh = func_800B6C24(SHADERS, STR(0x4D40));
        w = (uint16_t)func_800B42A4(sh, SHADERS);
        h = (uint16_t)func_800B425C(sh, SHADERS);
        for (k = 0; k != 0x19; k = (uint8_t)(k + 1)) {
            for (i = 0; i != 0x24; i = (uint8_t)(i + 1)) {
                F(ST(i), 0) = fmsubs(func_80004B70(), K(0x4F30), K(0x4F1C));
                F(ST(i), 4) = func_80004B70() * K(0x4F20);
                F(ST(i), 8) = fmsubs(func_80004B70(), K(0x4F30), K(0x4F1C));
                W(ST(i), 0xC) = *(const uint32_t *)0x800F4E88u;
                F(MV(i), 0xC) = fmsubs(func_80004B70(), K(0x4E74), K(0x4F34));
                F(MV(i), 0x10) = fmsubs(func_80004B70(), K(0x4E98), K(0x4E9C));
                F(MV(i), 0x14) = fmsubs(func_80004B70(), K(0x4E74), K(0x4F34));
                func_800BA620(ST(i), 0x7F, 0x7F, 0x7F, 0x7F, 0, 0);
            }
            W(self, 0x64) += func_800BAAA4(type, sh, SHADERS, 0x24, ST(0), MV(0), w, h);
        }
        return;
    }
    case 28: {
        uint8_t *cnt = self + 4;
        if (cnt[c] == 6) cnt[c] = 0;
        cnt[c] = cnt[c] + 1;
        func_800825F8((char *)L + 0xBC0, STR(0x4C0C), (uint8_t)cnt[c] + (c & 1) * 6);
        geo = func_800B6CC8(GEOS, (char *)L + 0xBC0);
        LB(0x764) = 0;
        LB(0x765) = 0x32;
        LF(0x760) = K(0x4F34);
        LF(0x798) = K(0x4E58);
        LF(0x79C) = pos[0];
        LF(0x7A0) = pos[1];
        LF(0x7A4) = pos[2];
        LF(0x7A8) = K(0x4E44);
        LF(0x780) = K(0x4E74);
        LF(0x794) = K(0x4F38);
        LF(0x7AC) = K(0x4F38);
        LF(0x7B0) = K(0x4E74);
        LF(0x7B4) = K(0x4F38);
        LF(0x758) = K(0x4F34);
        LF(0x75C) = K(0x4E58);
        LF(0x770) = K(0x4E58);
        LF(0x774) = K(0x4E58);
        LF(0x778) = K(0x4E58);
        LF(0x77C) = K(0x4E58);
        LF(0x784) = K(0x4E58);
        LF(0x788) = K(0x4E58);
        LF(0x78C) = K(0x4E58);
        LF(0x790) = K(0x4E58);
        LF(0x76C) = K(0x4F38);
        goto instance;
    }
    case 29: {
        uint8_t *cnt = self + 4;
        uint32_t tag = alt * 10;
        if (cnt[c] == 6) cnt[c] = 0;
        cnt[c] = cnt[c] + 1;
        func_800825F8((char *)L + 0xBC0, STR(0x4C0C), (uint8_t)cnt[c] + (c & 1) * 6);
        copy3(L + 0xBD0, MGR + c * 0xB400 + 0x10000 - 0x7408);
        geo = func_800B6CC8(GEOS, (char *)L + 0xBC0);
        if (scale < K(0x4F3C)) {
            LB(0x764) = 0;
            LB(0x765) = 0x32;
            LB(0x767) = tag;
            if (alt == 0) {
                LF(0x7B0) = K(0x4E74);
                LF(0x7B4) = K(0x4F38);
                LF(0x75C) = K(0x4E90);
                LF(0x760) = K(0x4F34);
                LF(0x7AC) = K(0x4F38);
                LF(0x758) = K(0x4F34);
            } else {
                LF(0x7B0) = K(0x4E90);
                LF(0x7B4) = K(0x4E48);
                LF(0x75C) = K(0x4F38);
                LF(0x760) = K(0x4E74);
                LF(0x7AC) = K(0x4E48);
                LF(0x758) = K(0x4E74);
            }
            goto diag1;
        diag1:
            LF(0x798) = K(0x4E58);
            LF(0x79C) = LF(0xBD0);
            LF(0x7A0) = LF(0xBD4);
            LF(0x7A4) = LF(0xBD8);
            LF(0x7A8) = K(0x4E44);
            LF(0x76C) = LF(0x7AC);
            LF(0x780) = LF(0x7B0);
            LF(0x794) = LF(0x7B4);
            LF(0x770) = K(0x4E58);
            LF(0x774) = K(0x4E58);
            LF(0x778) = K(0x4E58);
            LF(0x77C) = K(0x4E58);
            LF(0x784) = K(0x4E58);
            LF(0x788) = K(0x4E58);
            LF(0x78C) = K(0x4E58);
            LF(0x790) = K(0x4E58);
            W(self, 0x68) += func_800BAE58(type, geo, GEOS, L + 0x76C, L + 0x758, 0);
        }
        if ((double)scale < *(const double *)0x800F4F40u) {
            LB(0x767) = tag + 1;
            LB(0x764) = 0;
            LB(0x765) = 0x32;
            if (alt == 0) {
                LF(0x7B0) = K(0x4E74);
                LF(0x7B4) = K(0x4F38);
                LF(0x75C) = K(0x4E8C);
                LF(0x760) = K(0x4E58);
                LF(0x7AC) = K(0x4F38);
                LF(0x758) = K(0x4E58);
            } else {
                LF(0x7B0) = K(0x4E90);
                LF(0x7B4) = K(0x4E48);
                LF(0x75C) = K(0x4E44);
                LF(0x760) = K(0x4E58);
                LF(0x7AC) = K(0x4E48);
                LF(0x758) = K(0x4E58);
            }
            LF(0x798) = K(0x4E58);
            LF(0x79C) = LF(0xBD0);
            LF(0x7A0) = LF(0xBD4);
            LF(0x7A4) = LF(0xBD8);
            LF(0x7A8) = K(0x4E44);
            LF(0x76C) = LF(0x7AC);
            LF(0x780) = LF(0x7B0);
            LF(0x794) = LF(0x7B4);
            LF(0x770) = K(0x4E58);
            LF(0x774) = K(0x4E58);
            LF(0x778) = K(0x4E58);
            LF(0x77C) = K(0x4E58);
            LF(0x784) = K(0x4E58);
            LF(0x788) = K(0x4E58);
            LF(0x78C) = K(0x4E58);
            LF(0x790) = K(0x4E58);
            W(self, 0x68) += func_800BAE58(type, geo, GEOS, L + 0x76C, L + 0x758, 0);
        }
        LB(0x767) = tag + 2;
        LB(0x764) = 0;
        LB(0x765) = 0x32;
        {
            float a = alt == 0 ? K(0x4E74) : K(0x4E90), b = alt == 0 ? K(0x4F48) : K(0x4F4C);
            LF(0x7B4) = a;
            LF(0x75C) = K(0x4E58);
            LF(0x760) = b;
            LF(0x7AC) = a;
            LF(0x7B0) = a;
            LF(0x758) = b;
        }
        LF(0x79C) = LF(0xBD0);
        LF(0x7A0) = LF(0xBD4);
        LF(0x7A4) = LF(0xBD8);
        LF(0x7A8) = K(0x4E44);
        LF(0x76C) = LF(0x7AC);
        LF(0x780) = LF(0x7B0);
        LF(0x794) = LF(0x7B4);
        LF(0x770) = K(0x4E58);
        LF(0x774) = K(0x4E58);
        LF(0x778) = K(0x4E58);
        LF(0x77C) = K(0x4E58);
        LF(0x784) = K(0x4E58);
        LF(0x788) = K(0x4E58);
        LF(0x78C) = K(0x4E58);
        LF(0x790) = K(0x4E58);
        LF(0x798) = K(0x4E58);
        W(self, 0x68) += func_800BAE58(type, geo, GEOS, L + 0x76C, L + 0x758, 0);
        if (cnt[c] == 6) cnt[c] = 0;
        cnt[c] = cnt[c] + 1;
        func_800825F8((char *)L + 0xBC0, STR(0x4C0C), (uint8_t)cnt[c] + (c & 1) * 6);
        geo = func_800B6CC8(GEOS, (char *)L + 0xBC0);
        LB(0x767) = tag + 3;
        LB(0x764) = 0;
        LB(0x765) = 0x5A;
        if (alt == 0) {
            LF(0x7B4) = K(0x4F34);
            LF(0x7B0) = K(0x4E74);
            LF(0x760) = K(0x4F50);
            LF(0x7AC) = K(0x4F34);
            LF(0x758) = K(0x4F50);
        } else {
            LF(0x7B4) = K(0x4E74);
            LF(0x7B0) = K(0x4E90);
            LF(0x760) = K(0x4F54);
            LF(0x7AC) = K(0x4E74);
            LF(0x758) = K(0x4F54);
        }
        LF(0x75C) = K(0x4E58);
        LF(0x798) = K(0x4E58);
        LF(0x79C) = LF(0xBD0);
        LF(0x7A0) = LF(0xBD4);
        LF(0x7A4) = LF(0xBD8);
        LF(0x7A8) = K(0x4E44);
        LF(0x76C) = LF(0x7AC);
        LF(0x780) = LF(0x7B0);
        LF(0x794) = LF(0x7B4);
        LF(0x770) = K(0x4E58);
        LF(0x774) = K(0x4E58);
        LF(0x778) = K(0x4E58);
        LF(0x77C) = K(0x4E58);
        LF(0x784) = K(0x4E58);
        LF(0x788) = K(0x4E58);
        LF(0x78C) = K(0x4E58);
        LF(0x790) = K(0x4E58);
        goto instance;
    }
    case 30: {
        uint8_t *obj = (uint8_t *)W(MGR + 0x30000, -0x2780);
        uint32_t passes, cnt, k, i;
        uint8_t *slot;
        sh = func_800B6C24(SHADERS, STR(0x4D48));
        w = (uint16_t)func_800B42A4(sh, SHADERS);
        h = (uint16_t)func_800B425C(sh, SHADERS);
        if (alt == 0) {
            passes = 3;
            cnt = 0x19;
            slot = obj + 0x194;
        } else {
            passes = 1;
            cnt = 5;
            slot = obj + 0xE78;
        }
        for (k = 0; k != passes; k = (uint8_t)(k + 1)) {
            for (i = 0; i != cnt; i = (uint8_t)(i + 1)) {
                uint32_t t;
                F(ST(i), 4) = K(0x4EB4);
                F(ST(i), 0xC) = fmadds(func_80004B70(), K(0x4F58), K(0x4F5C));
                B(MV(i), 0x19) = func_80004C18(0, 7);
                t = func_80004C18(0, 3);
                B(MV(i), 0x1B) = t;
                func_800BA620(ST(i), 0x7F, 0x7F, 0x7F, 0x7F, (B(MV(i), 0x19) << 3) & 0x7E0, (t << 5) & 0x1FE0);
                W(MV(i), 0x24) = (uint32_t)slot;
                slot += 0x2C;
            }
            W(self, 0x64) += func_800BAAA4(type, sh, SHADERS, cnt & 0xFFFF, ST(0), MV(0), (w >> 1) & 0xFFFF, (h >> 2) & 0xFFFF);
        }
        return;
    }
    case 31: {
        static const uint16_t names[2][3] = {{0x4D50, 0x4D58, 0x4D60}, {0x4D68, 0x4D70, 0x4D78}};
        const double bias = *(const double *)0x800F4F60u;
        int k;
        LF(0x798) = K(0x4E58);
        LF(0x79C) = pos[0];
        LF(0x7A0) = pos[1];
        LF(0x7A4) = pos[2];
        LB(0x764) = 0;
        LB(0x765) = *(const uint8_t *)0x800FC963u;
        unit_matrix(L);
        LF(0x7A8) = K(0x4E44);
        if (alt == 0) {
            uint32_t a = (uint32_t)(int)scale & 0xFFFF;
            LF(0x774) = SIN_T[a];
            LF(0x78C) = COS_T[a];
            LF(0x76C) = COS_T[a];
        }
        for (k = 0; k < 3; k++) {
            float r;
            geo = func_800B6CC8(MGR + 0x1E0, STR(names[alt != 0][k]));
            LF(0x758) = (float)((double)func_80004B70() + bias);
            r = func_80004B70();
            LF(0x75C) = r + r + K(0x4E44);
            LF(0x760) = (float)((double)func_80004B70() + bias);
            if (k == 2) break;
            W(self, 0x68) += func_800BAE58(type, geo, MGR + 0x1E0, L + 0x76C, L + 0x758, 0);
        }
        list = MGR + 0x1E0;
        goto instance_list;
    }
    case 32: {
        uint8_t *pl = MGR + c * 0xB400 + 0x10000;
        list = MGR + c * 0x30 + 0x120;
        geo = func_800B6CC8(list, STR(0x4D80));
        unit_matrix(L);
        *(uint16_t *)(L + 0x768) = 0;
        LF(0x798) = K(0x4E58);
        LB(0x766) = c;
        LF(0x79C) = F(pl, -0x73FC);
        LF(0x7A0) = F(pl, -0x73F8);
        LF(0x7A8) = K(0x4E44);
        LF(0x7A4) = F(pl, -0x73F4);
        LF(0x794) = K(0x4ED4);
        LF(0x76C) = K(0x4ED4);
        LF(0x780) = K(0x4ED4);
        goto instance_list;
    }
    case 34: {
        uint32_t i;
        sh = func_800B6C24(SHADERS, STR(0x4C04));
        w = (uint16_t)func_800B42A4(sh, SHADERS);
        h = (uint16_t)func_800B425C(sh, SHADERS);
        for (i = 0; i < 0x20; i++) {
            F(ST(i), 4) = K(0x4F68);
            F(ST(i), 0xC) = K(0x4E44);
            func_800BA620(ST(i), 0x7F, 0x7F, 0x7F, 0x7F, 0, 0);
            W(MV(i), 0x1C) = 0;
            B(MV(i), 0x18) = 0;
            F(MV(i), 0xC) = fmsubs(func_80004B70(), K(0x4F6C), K(0x4F70));
            F(MV(i), 0x10) = fmadds(func_80004B70(), K(0x4E3C), K(0x4EB8)) * scale;
            F(MV(i), 0x20) = fmadds(func_80004B70(), scale, K(0x4F24));
            F(MV(i), 0) = fmadds(fmsubs(func_80004B70(), K(0x4F74), K(0x4E3C)), scale, pos[0]);
            F(MV(i), 4) = fmadds(fmsubs(func_80004B70(), K(0x4F74), K(0x4E3C)), scale, pos[1]);
            F(MV(i), 8) = fmadds(fmsubs(func_80004B70(), K(0x4F74), K(0x4E3C)), scale, pos[2]);
        }
        n = 0x20;
        w = (w / 5) & 0xFFFF;
        h = (h / 5) & 0xFFFF;
        goto particles;
    }
    case 36: {
        uint8_t *a = self + 0x6C, *b = self + 0x72;
        int k;
        a[alt] = (uint8_t)(a[alt] + 1) % 5;
        b[alt] = (uint8_t)(b[alt] + 1) % 5;
        func_800825F8((char *)L + 0xBC0, STR(0x4D88), (const char *)0x80182707u + alt * 4, a[alt] + 1);
        geo = func_800B6CC8(MGR + 0x1E0, (char *)L + 0xBC0);
        LB(0x766) = a[alt];
        LB(0x764) = 0;
        LB(0x765) = 0x3C;
        copy3(L + 0xBD0, data);
        LF(0x7AC) = K(0x4E74);
        *(uint16_t *)(L + 0x768) = c;
        LB(0x767) = alt;
        LF(0x798) = K(0x4E58);
        LF(0x79C) = pos[0];
        LF(0x7A0) = pos[1];
        unit_matrix(L);
        LF(0x7A4) = pos[2];
        LF(0x7A8) = K(0x4E44);
        func_80003AEC(L + 0x76C, (float *)(L + 0xBD0));
        for (k = 0x76C; k <= 0x794; k += 4)
            if (k != 0x778 && k != 0x788) LF(k) = LF(k) / K(0x4EE4);
        list = MGR + 0x1E0;
        goto instance_list;
    }
    case 37: {
        uint32_t i;
        sh = func_800B6C24(SHADERS, STR(0x4CD0));
        w = (uint16_t)func_800B42A4(sh, SHADERS);
        h = (uint16_t)func_800B425C(sh, SHADERS);
        for (i = 0; i <= 5; i++) {
            F(ST(i), 0) = pos[0];
            F(ST(i), 4) = pos[1];
            F(ST(i), 8) = pos[2];
            F(ST(i), 0xC) = K(0x4E88);
            func_800BA620(ST(i), 0x7F, 0x7F, 0x7F, 0x7F, 0, 0);
            B(MV(i), 0x18) = 0x28;
            F(MV(i), 0xC) = func_80004B70() - K(0x4E8C);
            F(MV(i), 0x10) = K(0x4E8C);
            F(MV(i), 0x14) = func_80004B70() - K(0x4E8C);
            func_800037F8((float *)(MV(i) + 0xC));
            F(MV(i), 0xC) = F(MV(i), 0xC) * K(0x4F24);
            F(MV(i), 0x10) = K(0x4E58);
            F(MV(i), 0x14) = F(MV(i), 0x14) * K(0x4F24);
        }
        n = 6;
        w >>= 2;
        h >>= 2;
        goto particles;
    }
    case 38: {
        uint32_t i;
        sh = func_800B6C24(SHADERS, STR(0x4CD0));
        w = (uint16_t)func_800B42A4(sh, SHADERS);
        h = (uint16_t)func_800B425C(sh, SHADERS);
        for (i = 0; i <= 5; i++) {
            int k;
            F(ST(i), 0) = fmadds(func_80004B70() - K(0x4E8C), K(0x4F0C), pos[0]);
            F(ST(i), 4) = fmadds(func_80004B70() - K(0x4E8C), K(0x4F0C), pos[1]);
            F(ST(i), 8) = fmadds(func_80004B70() - K(0x4E8C), K(0x4F0C), pos[2]);
            func_800BA620(ST(i), 0x7F, 0x7F, 0x7F, 0x7F, 0, 0);
            B(MV(i), 0x19) = 0;
            B(MV(i), 0x18) = 0xA;
            B(MV(i), 0x1B) = func_80004C18(0, 5);
            for (k = 0; k < 3; k++) {
                float r1 = func_80004B70(), r2 = func_80004B70();
                F(MV(i), 0xC + k * 4) = fmadds(r1 * K(0x4F38), F(data, k * 4), (r2 - K(0x4E8C)) * K(0x4E8C));
            }
            F(MV(i), 0x20) = fmadds(func_80004B70(), K(0x4EF0), K(0x4E44));
            F(MV(i), 0) = K(0x4E88);
            F(ST(i), 0xC) = F(MV(i), 0x20) * K(0x4E88);
        }
        n = 6;
        w >>= 2;
        h >>= 2;
        goto particles;
    }
    case 39: {
        uint8_t *cam = (uint8_t *)W(MGR + 0x30000, -0x2788);
        uint32_t j, m;
        LF(0xBD0) = pos[0] - F(cam, 0x2F8);
        LF(0xBD4) = pos[1] - F((uint8_t *)W(MGR + 0x30000, -0x2788), 0x2FC);
        LF(0xBD8) = pos[2] - F((uint8_t *)W(MGR + 0x30000, -0x2788), 0x300);
        func_800037F8((float *)(L + 0xBD0));
        func_800038C0((float *)(L + 0xBE0), (float *)(L + 0xBD0), (float *)((uint8_t *)W(MGR + 0x30000, -0x2788) + 0x304));
        func_800037F8((float *)(L + 0xBE0));
        func_800038C0((float *)(L + 0xBF0), (float *)(L + 0xBE0), (float *)(L + 0xBD0));
        func_800037F8((float *)(L + 0xBF0));
        for (j = 1; j != 5; j = (uint8_t)(j + 1)) {
            func_800825F8((char *)L + 0xBC0, (alt & 2) ? STR(0x4D90) : STR(0x4D98), j);
            geo = func_800B6CC8(GEOS, (char *)L + 0xBC0);
            LB(0x764) = 0;
            LB(0x765) = j * 5;
            LB(0x767) = alt & 3;
            LF(0x7AC) = K(0x4E44);
            for (m = 0; m != 5; m = (uint8_t)(m + 1)) {
                uint32_t a = func_80004C18(0, 0x167) & 0xFFFF;
                float cs = COS_T[a], sn = SIN_T[a], r;
                float x, y, z;
                r = (func_80004B70() - K(0x4E7C)) * K(0x4E8C);
                x = fmadds(cs, LF(0xBE0), sn * LF(0xBF0));
                y = fmadds(cs, LF(0xBE4), sn * LF(0xBF4));
                z = fmadds(cs, LF(0xBE8), sn * LF(0xBF8));
                LF(0xC00) = fmadds(r, LF(0xBD0), x);
                LF(0xC04) = fmadds(r, LF(0xBD4), y);
                LF(0xC08) = fmadds(r, LF(0xBD8), z);
                LF(0x79C) = pos[0];
                LF(0x7A0) = pos[1];
                LF(0x7A4) = pos[2];
                unit_matrix(L);
                LF(0x798) = K(0x4E58);
                LF(0x7A8) = K(0x4E44);
                func_80003C20(L + 0x76C, (float *)(L + 0xC00));
                if (alt & 1) {
                    LF(0x76C) = LF(0x76C) / K(0x4EE4);
                    LF(0x770) = LF(0x770) / K(0x4EE4);
                    LF(0x774) = LF(0x774) / K(0x4EE4);
                } else {
                    LF(0x76C) = LF(0x76C) * K(0x4F0C);
                    LF(0x770) = LF(0x770) * K(0x4F0C);
                    LF(0x774) = LF(0x774) * K(0x4F0C);
                }
                W(self, 0x68) += func_800BAE58(type, geo, GEOS, L + 0x76C, L + 0x758, 0);
            }
        }
        if (!(alt & 4)) return;
        geo = func_800B6CC8(GEOS, STR(0x4DA0));
        LB(0x764) = 0;
        LB(0x765) = (alt & 1) ? 0x14 : 5;
        LF(0x798) = K(0x4E58);
        LF(0x79C) = pos[0];
        LF(0x7A0) = pos[1];
        LF(0x7A4) = pos[2];
        LF(0x7A8) = K(0x4E44);
        LF(0xBD0) = -LF(0xBD0);
        LF(0xBD4) = -LF(0xBD4);
        LF(0xBD8) = -LF(0xBD8);
        LF(0x7AC) = K(0x4E44);
        LB(0x767) = alt;
        unit_matrix(L);
        func_80003D54(L + 0x76C, (float *)(L + 0xBD0));
        {
            int k;
            for (k = 0x76C; k <= 0x794; k += 4) {
                if (k == 0x778 || k == 0x788) continue;
                if (alt & 1) LF(k) = LF(k) / K(0x4F18);
                else LF(k) = LF(k) * K(0x4F0C);
            }
        }
        goto instance;
    }
    case 40: {
        uint8_t *cam = (uint8_t *)W(MGR + 0x30000, -0x2788);
        uint32_t passes = 1, k, i;
        copy3(L + 0xBC0, cam + 0x2F8);
        LF(0xBC0) = LF(0xBC0) - pos[0];
        LF(0xBC4) = LF(0xBC4) - pos[1];
        LF(0xBC8) = LF(0xBC8) - pos[2];
        geo = func_800B6CC8(GEOS, STR(0x4DA8));
        LB(0x765) = 0x19;
        LF(0x79C) = pos[0];
        LF(0x7A0) = pos[1];
        LF(0x7A4) = pos[2];
        LB(0x764) = 0;
        LF(0x7AC) = K(0x4E44);
        LB(0x767) = 0;
        unit_matrix(L);
        LF(0x798) = K(0x4E58);
        LF(0x7A8) = K(0x4E44);
        W(self, 0x68) += func_800BAE58(type, geo, GEOS, L + 0x76C, L + 0x758, 0);
        geo = func_800B6CC8(GEOS, STR(0x4C68));
        LB(0x765) = 0xA;
        LB(0x767) = 1;
        LF(0x79C) = pos[0];
        LF(0x7A0) = pos[1];
        LF(0x7A4) = pos[2];
        LB(0x764) = 0;
        LF(0x7AC) = K(0x4E44);
        unit_matrix(L);
        LF(0x798) = K(0x4E58);
        LF(0x7A8) = K(0x4E44);
        func_80003A0C(L + 0x76C, (float *)(L + 0xBC0));
        LF(0x780) = LF(0x780) * K(0x4E3C);
        LF(0x784) = LF(0x784) * K(0x4E3C);
        LF(0x77C) = LF(0x77C) * K(0x4E3C);
        LF(0x76C) = LF(0x76C) * K(0x4F74);
        LF(0x770) = LF(0x770) * K(0x4F74);
        LF(0x774) = LF(0x774) * K(0x4F74);
        W(self, 0x68) += func_800BAE58(type, geo, GEOS, L + 0x76C, L + 0x758, 0);
        geo = func_800B6CC8(GEOS, STR(0x4DB0));
        {
            float s = K(0x4E44) / K(0x4F0C);
            LB(0x765) = 0xF;
            LB(0x767) = 2;
            LB(0x764) = 0;
            LF(0x79C) = pos[0];
            LF(0x7A0) = pos[1];
            LF(0x7A4) = pos[2];
            LF(0x7AC) = K(0x4E44);
            unit_matrix(L);
            LF(0x794) = s;
            LF(0x798) = K(0x4E58);
            LF(0x7A8) = K(0x4E44);
            LF(0x76C) = s;
        }
        W(self, 0x68) += func_800BAE58(type, geo, GEOS, L + 0x76C, L + 0x758, 0);
        sh = func_800B6C24(SHADERS, STR(0x4C04));
        w = (uint16_t)func_800B42A4(sh, SHADERS);
        h = (uint16_t)func_800B425C(sh, SHADERS);
        copy3(L + 0xBD0, pos);
        if (alt == 1) passes = 5;
        for (k = 0; k != passes; k = (uint8_t)(k + 1)) {
            for (i = 0; i != 7; i = (uint8_t)(i + 1)) {
                F(ST(i), 0) = LF(0xBD0);
                F(ST(i), 4) = LF(0xBD4);
                F(ST(i), 8) = LF(0xBD8);
                if (i != 0) {
                    F(ST(i), 0) = fmadds(func_80004B70() - K(0x4E8C), K(0x4F78), F(ST(i), 0));
                    F(ST(i), 4) = fmadds(func_80004B70() - K(0x4E8C), K(0x4F78), F(ST(i), 4));
                    F(ST(i), 8) = fmadds(func_80004B70() - K(0x4E8C), K(0x4F78), F(ST(i), 8));
                }
                func_800BA620(ST(i), 0x7F, 0x7F, 0x7F, 0x7F, 0, 0);
                B(MV(i), 0x1B) = 0;
                B(MV(i), 0x19) = 0;
                F(MV(i), 0x10) = K(0x4E58);
                if (i == 0) F(ST(0), 0xC) = K(0x4F7C);
                else F(ST(i), 0xC) = fmadds(func_80004B70(), K(0x4F80), K(0x4E6C));
            }
            W(self, 0x64) += func_800BAAA4(type, sh, SHADERS, 7, ST(0), MV(0), (w / 5) & 0xFFFF, (h / 5) & 0xFFFF);
            LF(0xBD0) = fmadds(func_80004B70() - K(0x4E8C), K(0x4EBC), pos[0]);
            LF(0xBD4) = fmadds(func_80004B70() - K(0x4E8C), K(0x4F0C), pos[1]);
            LF(0xBD8) = fmadds(func_80004B70() - K(0x4E8C), K(0x4EBC), pos[2]);
        }
        return;
    }
    case 43: {
        uint8_t *cam;
        float d0, d1, d2, s;
        LF(0xBC8) = (pos[2] + F(data, 8)) * K(0x4E8C);
        LF(0xBC0) = (pos[0] + F(data, 0)) * K(0x4E8C);
        LF(0xBC4) = (pos[1] + F(data, 4)) * K(0x4E8C);
        func_800825F8((char *)L + 0xBD0, STR(0x4DB8), c + 1);
        geo = func_800B6CC8(GEOS, (char *)L + 0xBD0);
        d2 = F(data, 8) - pos[2];
        d0 = F(data, 0) - pos[0];
        d1 = F(data, 4) - pos[1];
        LF(0x798) = K(0x4E58);
        LF(0x79C) = LF(0xBC0);
        LF(0x7A0) = LF(0xBC4);
        LF(0x7A4) = LF(0xBC8);
        LF(0x7A8) = K(0x4E44);
        LF(0xBD8) = d0;
        LF(0xBDC) = d1;
        unit_matrix(L);
        LF(0xBE0) = d2;
        cam = (uint8_t *)W(MGR + 0x30000, -0x2788);
        copy3(L + 0xBE8, cam + 0x2F8);
        LF(0xBE8) = LF(0xBE8) - F((uint8_t *)W(MGR + 0x30000, -0x2788), 0x2EC);
        LF(0xBEC) = LF(0xBEC) - F((uint8_t *)W(MGR + 0x30000, -0x2788), 0x2F0);
        LF(0xBF0) = LF(0xBF0) - F((uint8_t *)W(MGR + 0x30000, -0x2788), 0x2F4);
        func_800038C0((float *)(L + 0xBF8), (float *)(L + 0xBE8), (float *)(L + 0xBD8));
        func_800037F8((float *)(L + 0xBF8));
        s = scale * func_800037C0((float *)(L + 0xBD8)) / K(0x4F84);
        LB(0x764) = 0;
        LB(0x767) = alt;
        LB(0x765) = 0xF;
        LF(0x774) = LF(0xBE0) / K(0x4F84);
        LF(0x76C) = LF(0xBD8) / K(0x4F84);
        LF(0x770) = LF(0xBDC) / K(0x4F84);
        LF(0x784) = LF(0xC00) * s;
        LF(0x77C) = LF(0xBF8) * s;
        LF(0x780) = LF(0xBFC) * s;
        goto instance;
    }
    case 44: {
        float s;
        LF(0xBC8) = (pos[2] + F(data, 8)) * K(0x4E8C);
        LF(0xBC0) = (pos[0] + F(data, 0)) * K(0x4E8C);
        LF(0xBC4) = (pos[1] + F(data, 4)) * K(0x4E8C);
        geo = func_800B6CC8(GEOS, alt == 0 ? STR(0x4DC0) : alt == 1 ? STR(0x4DC8) : STR(0x4DD0));
        LF(0x798) = K(0x4E58);
        LF(0x79C) = LF(0xBC0);
        LF(0x7A0) = LF(0xBC4);
        LF(0x7A4) = LF(0xBC8);
        LF(0x7A8) = K(0x4E44);
        unit_matrix(L);
        LB(0x766) = c;
        if (c != 0) copy3(L + 0x7AC, MGR + 0x10000 - 0x4B0C);
        LF(0xBD0) = F(data, 0) - pos[0];
        LF(0xBD8) = F(data, 8) - pos[2];
        LF(0xBD4) = F(data, 4) - pos[1];
        s = func_800037C0((float *)(L + 0xBD0)) / K(0x4EE4);
        LB(0x765) = 0x14;
        LB(0x764) = 0;
        LF(0x774) = LF(0xBD8) / K(0x4EE4);
        LF(0x76C) = LF(0xBD0) / K(0x4EE4);
        LF(0x770) = LF(0xBD4) / K(0x4EE4);
        LF(0x784) = LF(0x784) * s;
        LF(0x77C) = LF(0x77C) * s;
        LF(0x780) = LF(0x780) * s;
        goto instance;
    }
    case 45: {
        uint8_t *pl = MGR + c * 0xB400 + 0x10000;
        int k;
        float y;
        copy3(L + 0xBC0, pl - 0x4B0C);
        y = fmadds(F(pl, -0x4B10), K(0x4E98), LF(0xBC4));
        LF(0x798) = K(0x4E58);
        LF(0x79C) = LF(0xBC0);
        LF(0x7A0) = y;
        LF(0x7A4) = LF(0xBC8);
        LF(0xBC4) = y;
        unit_matrix(L);
        LF(0x7A8) = K(0x4E44);
        copy3(L + 0xBD0, (uint8_t *)W(MGR + 0x30000, -0x2788) + 0x2F8);
        LF(0xBD0) = LF(0xBD0) - LF(0xBC0);
        LF(0xBD4) = LF(0xBD4) - LF(0xBC4);
        LF(0xBD8) = LF(0xBD8) - LF(0xBC8);
        func_80003A0C(L + 0x76C, (float *)(L + 0xBD0));
        for (k = 0x76C; k <= 0x794; k += 4)
            if (k != 0x778 && k != 0x788) LF(k) = LF(k) * K(0x4F24);
        func_800037F8((float *)(L + 0xBD0));
        LB(0x765) = 0x19;
        LB(0x764) = 0;
        copy3(L + 0x758, L + 0xBD0);
        LF(0x7AC) = K(0x4E44);
        LF(0x758) = LF(0x758) * K(0x4F88);
        LF(0x75C) = LF(0x75C) * K(0x4F88);
        LF(0x760) = LF(0x760) * K(0x4F88);
        geo = func_800B6CC8(GEOS, STR(0x4C68));
        goto instance;
    }
    case 46: {
        uint32_t k, i;
        sh = func_800B6C24(SHADERS, STR(0x4C04));
        w = (uint16_t)func_800B42A4(sh, SHADERS) / 5;
        h = (uint16_t)func_800B425C(sh, SHADERS) / 5;
        for (k = 0; k <= 3; k++) {
            for (i = 0; i <= 0x23; i++) {
                F(ST(i), 0) = K(0x4E58);
                F(ST(i), 4) = K(0x4E58);
                F(ST(i), 8) = K(0x4E58);
                F(ST(i), 0xC) = K(0x4E6C);
                func_800BA620(ST(i), 0, 0, 0, 0, 0, 0);
                W(MV(i), 0x1C) = 0;
                B(MV(i), 0x18) = k * 9 + (i >> 2);
                F(MV(i), 0xC) = K(0x4E58);
                F(MV(i), 0x10) = func_80004B70() / K(0x4E70);
                F(MV(i), 0x14) = K(0x4E58);
                W(MV(i), 0x24) = (uint32_t)data;
            }
            W(self, 0x64) += func_800BAAA4(type, sh, SHADERS, 0x24, ST(0), MV(0), w & 0xFFFF, h & 0xFFFF);
        }
        return;
    }
    case 47: {
        uint32_t k, i;
        sh = func_800B6C24(SHADERS, STR(0x4DD8));
        w = (uint16_t)func_800B42A4(sh, SHADERS);
        h = (uint16_t)func_800B425C(sh, SHADERS);
        for (k = 0; k != 2; k++) {
            for (i = 0; i < 0x24; i++) {
                F(ST(i), 4) = K(0x4F68);
                F(ST(i), 0xC) = K(0x4F8C);
                func_800BA620(ST(i), 0x7F, 0x7F, 0x7F, 0x2A, 0, 0);
                W(MV(i), 0x1C) = 0;
                B(MV(i), 0x18) = func_80004C18(1, 0x53);
            }
            W(self, 0x64) += func_800BAAA4(type, sh, SHADERS, 0x24, ST(0), MV(0), w, h);
        }
        return;
    }
    case 48: {
        int i;
        sh = func_800B6C24(SHADERS, STR(0x4CBC));
        w = (uint16_t)func_800B42A4(sh, SHADERS);
        h = (uint16_t)func_800B425C(sh, SHADERS);
        for (i = 0; i <= 0x23; i++) {
            F(ST(i), 4) = K(0x4EFC);
            F(ST(i), 0xC) = K(0x4E4C);
            func_800BA620(ST(i), 0x7F, 0x7F, 0x7F, 0x7F, 0, 0);
            B(MV(i), 0x18) = (int)((float)i * K(0x4F00)) + 1;
            W(MV(i), 0x24) = (uint32_t)data;
        }
        n = 0x24;
        goto particles;
    }
    case 49: {
        uint32_t k, i;
        sh = func_800B6C24(SHADERS, STR(0x4DE0));
        w = (uint16_t)func_800B42A4(sh, SHADERS) / 5;
        h = (uint16_t)func_800B425C(sh, SHADERS) / 5;
        for (k = 0; k != 2; k++) {
            for (i = 0; i < 0x24; i++) {
                F(ST(i), 4) = K(0x4EFC);
                F(ST(i), 0xC) = K(0x4E4C);
                func_800BA620(ST(i), 0x7F, 0x7F, 0x7F, 0x7F, 0, 0);
                B(MV(i), 0x18) = func_80004C18(1, 0xAA);
                W(MV(i), 0x1C) = 0;
                F(MV(i), 0x20) = scale;
                copy3(MV(i), pos);
            }
            W(self, 0x64) += func_800BAAA4(type, sh, SHADERS, 0x24, ST(0), MV(0), w & 0xFFFF, h & 0xFFFF);
        }
        return;
    }
    case 50: {
        float g;
        geo = func_800B6CC8(GEOS, STR(0x4DE8));
        g = F((uint8_t *)W((uint8_t *)W(MGR, 0xF8) + geo * 0x9C, 0), 0x2C);
        LW(0x7B8) = (uint32_t)data;
        copy40(L + 0xBC0, STR(0x4DF0));
        copy40(L + 0x76C, L + 0xBC0);
        LF(0x7AC) = g * K(0x4EA0);
        LB(0x764) = 0;
        LF(0x758) = K(0x4F74);
        LF(0x7B0) = g;
        LF(0x7B4) = g;
        W(self, 0x68) += func_800BAE58(type, geo, GEOS, L + 0x76C, L + 0x758, 0);
        LF(0x758) = K(0x4F90);
        LF(0x7B4) = g + g;
        LF(0x7AC) = g + g;
        goto instance;
    }
    case 51: {
        uint32_t i;
        sh = func_800B6C24(SHADERS, STR(0x4CD0));
        w = (uint16_t)func_800B42A4(sh, SHADERS);
        h = (uint16_t)func_800B425C(sh, SHADERS);
        for (i = 0; i <= 5; i++) {
            F(ST(i), 0) = pos[0];
            F(ST(i), 4) = pos[1];
            F(ST(i), 8) = pos[2];
            F(ST(i), 0xC) = K(0x4E88);
            func_800BA620(ST(i), 0x7F, 0x7F, 0x7F, 0x7F, 0, 0);
            B(MV(i), 0x18) = 0x14;
            F(MV(i), 0xC) = func_80004B70() - K(0x4E8C);
            F(MV(i), 0x10) = K(0x4E8C);
            F(MV(i), 0x14) = func_80004B70() - K(0x4E8C);
            func_800037F8((float *)(MV(i) + 0xC));
            F(MV(i), 0xC) = F(MV(i), 0xC) * K(0x4E8C);
            F(MV(i), 0x10) = K(0x4E58);
            F(MV(i), 0x14) = F(MV(i), 0x14) * K(0x4E8C);
        }
        n = 6;
        w >>= 2;
        h >>= 2;
        goto particles;
    }
    case 52: {
        uint32_t k, i;
        sh = func_800B6C24(SHADERS, STR(0x4C04));
        w = (uint16_t)func_800B42A4(sh, SHADERS) / 5;
        h = (uint16_t)func_800B425C(sh, SHADERS) / 5;
        for (k = 0; k != 2; k = (uint8_t)(k + 1)) {
            for (i = 0; i != 0x20; i = (uint8_t)(i + 1)) {
                F(ST(i), 4) = K(0x4E84);
                F(ST(i), 0xC) = K(0x4E58);
                func_800BA620(ST(i), 0x7F, 0x7F, 0x7F, 0x7F, 0, 0);
                W(MV(i), 0x1C) = 0;
                B(MV(i), 0x18) = 0;
                B(MV(i), 0x19) = func_80004C18(1, 0x1E);
                W(MV(i), 0x24) = (uint32_t)data;
            }
            W(self, 0x64) += func_800BAAA4(type, sh, SHADERS, 0x20, ST(0), MV(0), w & 0xFFFF, h & 0xFFFF);
        }
        return;
    }
    case 53:
    case 54: {
        uint32_t i;
        sh = func_800B6C24(SHADERS, type == 53 ? STR(0x4E30) : STR(0x4DE0));
        w = (uint16_t)func_800B42A4(sh, SHADERS);
        h = (uint16_t)func_800B425C(sh, SHADERS);
        for (i = 0; i != 8; i = (uint8_t)(i + 1)) {
            F(ST(i), 0) = fmadds(func_80004B70() - K(0x4E8C), K(0x4E3C), pos[0]);
            F(ST(i), 4) = fmadds(func_80004B70() - K(0x4E8C), K(0x4E3C), pos[1]);
            F(ST(i), 8) = fmadds(func_80004B70() - K(0x4E8C), K(0x4E3C), pos[2]);
            F(ST(i), 0xC) = fmadds(func_80004B70(), K(0x4F38), K(0x4E48)) * K(0x4F28);
            func_800BA620(ST(i), 0x7F, 0x7F, 0x7F, 0x7F, 0, 0);
            F(MV(i), 0xC) = (func_80004B70() - K(0x4E8C)) * K(0x4E48);
            F(MV(i), 0x10) = func_80004B70();
            F(MV(i), 0x14) = (func_80004B70() - K(0x4E8C)) * K(0x4E48);
            B(MV(i), 0x18) = 0x28;
        }
        n = 8;
        if (type == 54) {
            w = (w / 5) & 0xFFFF;
            h = (h / 5) & 0xFFFF;
        }
        goto particles;
    }
    case 55: {
        uint8_t *cam = (uint8_t *)W(MGR + 0x30000, -0x2788);
        uint32_t i;
        copy3(L + 0xBE0, STR(0x4C70));
        LF(0xBC0) = F(cam, 0x2F8) - pos[0];
        LF(0xBC4) = F((uint8_t *)W(MGR + 0x30000, -0x2788), 0x2FC) - pos[1];
        LF(0xBC8) = F((uint8_t *)W(MGR + 0x30000, -0x2788), 0x300) - pos[2];
        func_800037F8((float *)(L + 0xBC0));
        LF(0xBC0) = LF(0xBC0) * K(0x4E90);
        LF(0xBC4) = LF(0xBC4) * K(0x4E90);
        LF(0xBC8) = LF(0xBC8) * K(0x4E90);
        func_800038C0((float *)(L + 0xBD0), (float *)(L + 0xBC0), (float *)(L + 0xBE0));
        func_800037F8((float *)(L + 0xBD0));
        sh = func_800B6C24(SHADERS, STR(0x4C28));
        w = (uint16_t)func_800B42A4(sh, SHADERS);
        h = (uint16_t)func_800B425C(sh, SHADERS);
        for (i = 0; i != 6; i = (uint8_t)(i + 1)) {
            F(ST(i), 4) = K(0x4E84);
            F(ST(i), 0xC) = K(0x4E88);
            func_800BA620(ST(i), 0x7F, 0x7F, 0x7F, 0x7F, 0, 0);
            copy3(MV(i) + 0xC, L + 0xBD0);
            F(MV(i), 0xC) = F(MV(i), 0xC) + (func_80004B70() - K(0x4E8C));
            F(MV(i), 0x10) = F(MV(i), 0x10) + (func_80004B70() - K(0x4E8C));
            F(MV(i), 0x14) = F(MV(i), 0x14) + (func_80004B70() - K(0x4E8C));
            F(MV(i), 0) = fmadds(func_80004B70(), K(0x4E98), K(0x4F94));
            F(MV(i), 4) = K(0x4EA0);
            F(MV(i), 0x20) = scale;
            copy3(MV(i) + 0x28, pos);
            B(MV(i), 0x1A) = 0;
            B(MV(i), 0x18) = func_80004C18(0, 2);
        }
        W(self, 0x64) += func_800BAAA4(type, sh, SHADERS, 6, ST(0), MV(0), (w / 5) & 0xFFFF, (h / 5) & 0xFFFF);
        sh = func_800B6C24(SHADERS, STR(0x4E30));
        w = (uint16_t)func_800B42A4(sh, SHADERS);
        h = (uint16_t)func_800B425C(sh, SHADERS);
        for (i = 0; i != 2; i = (uint8_t)(i + 1)) {
            F(ST(i), 4) = K(0x4E84);
            F(ST(i), 0xC) = K(0x4E88);
            func_800BA620(ST(i), 0x7F, 0x7F, 0x7F, 0x7F, 0, 0);
            copy3(MV(i) + 0xC, L + 0xBC0);
            F(MV(i), 0x10) = F(MV(i), 0x10) + fmadds(func_80004B70(), K(0x4E90), K(0x4F38));
            W(MV(i), 0x1C) = 0;
            B(MV(i), 0x18) = i * 15 + 3;
            copy3(MV(i) + 0x28, pos);
            B(MV(i), 0x1A) = 1;
        }
        n = 2;
        goto particles;
    }
    default:
        return;
    }
particles:
    W(self, 0x64) += func_800BAAA4(type, sh, SHADERS, n, ST(0), MV(0), w, h);
    return;
instance:
    list = GEOS;
instance_list:
    W(self, 0x68) += func_800BAE58(type, geo, list, xf, desc, 0);
}
}
