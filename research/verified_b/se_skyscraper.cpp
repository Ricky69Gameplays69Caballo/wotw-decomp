// SpecialEvents/SE_Skyscraper: rooftop arena event (0x80075CB4..0x8007672C). Two lifts (animated objects this+0x1E8C,
// frames this+0x1EA0) rise and fall at the roof edges; players standing on a lift at its top frame get thrown, the lift
// height blocks movement otherwise. During the event (this+0xB96 == 2) 24 swinging platforms (records of 0xC8 at
// this+0xBBC: +0x9C active, +0xA0 falling, +0xA4 swing step, +0xAC/+0xB8 heights, +0xB4/+0xBC base, +0xC4 radius) knock
// players down when they come close.
#include <stdint.h>
extern "C" {

int func_800B6CC8(uint8_t *list, const char *name);                     // PSR_ReturnGeometryFromID
void func_8000C314(uint8_t *anims, const char *name);                   // load the arena animation set
void func_80079E4C(uint8_t *path, uint32_t spline);
int func_80004C18(int lo, int hi);                                      // DUN_RandomNumber
void func_800B1F58(uint8_t *list, uint8_t *geo, uint32_t alpha);       // PSR_SetObjectAlpha
void func_8007B9F8(uint32_t bank, uint8_t *handle);
void func_8007B9D4(uint32_t bank, uint8_t *handle);
void func_8002B37C(uint8_t *camera, uint32_t id);
void func_80043E84(uint8_t *player);                                    // release the player
void func_80043A90(uint8_t *player, uint32_t a, uint32_t b, float amount);   // throw the player
void func_80043CF4(uint8_t *player);                                    // knock the player down
float func_800810E4(float x);                                           // sqrtf

#define MGR (*(uint8_t **)0x801A5B44u)
#define B(p, o) (*(uint8_t *)((uint8_t *)(p) + (o)))
#define H(p, o) (*(uint16_t *)((uint8_t *)(p) + (o)))
#define W(p, o) (*(uint32_t *)((uint8_t *)(p) + (o)))
#define F(p, o) (*(float *)((uint8_t *)(p) + (o)))
#define K(a) (*(const float *)(0x800F0000u + (a)))
#define STR(a) ((const char *)(0x800F0000u + (a)))
#define GEOLIST (MGR + 0x1E0)
#define CAM ((uint8_t *)W(MGR + 0x30000, -0x2788))
#define BANK W(MGR + 0x30000, -0x276C)
#define NPLAYERS B(MGR + 0x30000, -0x278C)
#define TICKS_PER_SEC (*(const uint32_t *)0x800FC960u)

static inline float fmadds(float a, float b, float c) {
    float r;
    __asm__("fmadds %0,%1,%2,%3" : "=f"(r) : "f"(a), "f"(b), "f"(c));
    return r;
}

void LoadAndInitialiseData__13CSkyscraperSE(uint8_t *self) {
    uint32_t g, i, k;
    uint8_t *src;
    g = func_800B6CC8(GEOLIST, STR(0x669C));
    B(self, 4) = g;
    F(self, 8) = F((uint8_t *)W((uint8_t *)W(MGR, 0x1E8) + (uint8_t)g * 0x9C, 0), 0x2C);
    B(self, 0x10) = func_800B6CC8(GEOLIST, STR(0x66A4));
    B(self, 0x11) = func_800B6CC8(GEOLIST, STR(0x66AC));
    B(self, 0x12) = func_800B6CC8(GEOLIST, STR(0x66B4));
    B(self, 0x13) = func_800B6CC8(GEOLIST, STR(0x66BC));
    B(self, 0x14) = func_800B6CC8(GEOLIST, STR(0x66C4));
    B(self, 0x15) = func_800B6CC8(GEOLIST, STR(0x66CC));
    func_80079E4C(self + 0x18, W(MGR, 0x4F4));
    g = func_800B6CC8(GEOLIST, STR(0x66D4));
    for (i = 0; i != 0x18; i++) {
        src = (uint8_t *)W(MGR, 0x1E8) + g * 0x9C;
        for (k = 0; k < 0x9C; k += 4) W(self + 0xBBC + i * 0xC8, k) = W(src, k);
    }
    func_8000C314(self + 0x1E8C, STR(0x66DC));
    W(self, 0xB9C) = 1;
}

void func_80075E70(uint8_t *self) {
    uint8_t *m;
    uint32_t i;
    B(self, 0xB96) = 0;
    W(self, 0xB98) = func_80004C18(TICKS_PER_SEC * 20, TICKS_PER_SEC * 30);
    m = (uint8_t *)W(MGR, 0x4F8);
    F(self, 0xBA0) = F(m, 0) - K(0x66F4);
    F(self, 0xBA4) = F(m, 4) + K(0x66F8);
    F(self, 0xBA8) = F(m, 8);
    F(self, 0xBAC) = F(m, 0xC);
    F(self, 0xBB0) = F(m, 0x10) + K(0x66F8);
    B(self, 0xBB9) = 0xC7;
    B(self, 0xBB8) = 0xC7;
    F(self, 0xBB4) = F(m, 0x14) - K(0x66F4);
    for (i = 0; i != 0x18; i++) {
        W(self + 0xC58, i * 0xC8) = 0;
        func_800B1F58(GEOLIST, self + 0xBBC + i * 0xC8, 0x7F);
    }
    B(self, 0x1E7C) = 0;
    W(self, 0x1E80) = 0;
    for (i = 0; i != 6; i++) func_800B1F58(GEOLIST, (uint8_t *)W(MGR, 0x1E8) + B(self + 0x10, i) * 0x9C, 0x7F);
    if (W(self, 0xB9C)) {
        uint8_t *a = (uint8_t *)W(self, 0x1E94);
        for (i = 0; i != W(self, 0x1E8C); i = (uint8_t)(i + 1)) {
            if (i == 0) W(self, 0x1EA0) = W(a, 8) >> 1;
            else W(self + 0x1EA0, i * 4) = W(a, 4);
            a += 0x20;
        }
    }
    func_8007B9F8(BANK, self + 0x1E84);
    W(self, 0xB9C) = 1;
}

void func_80076028(uint8_t *self) {
    func_8007B9F8(BANK, self + 0x1E84);
}

void func_8007605C(uint8_t *self) {
    uint8_t *vt;
    uint32_t p;
    if (W(self, 0x1E80)) {
        W(self, 0x1E80) = 0;
        func_8007B9D4(BANK, self + 0x1E84);
    }
    if (B(self, 0xBB8) != 0xC7) {
        func_8002B37C(CAM, B(self, 0xBB8));
        B(self, 0xBB8) = 0xC7;
    }
    if (B(self, 0xBB9) != 0xC7) {
        func_8002B37C(CAM, B(self, 0xBB9));
        B(self, 0xBB9) = 0xC7;
    }
    W(self, 0xB9C) = 0;
    vt = (uint8_t *)W(self, 0);
    ((void (*)(uint8_t *))W(vt, 0x1C))(self + (int16_t)H(vt, 0x18));   // virtual Reset()
    B(self, 0xB96) = 0;
    W(self, 0xB98) = 0;
    for (p = 0; p < NPLAYERS; p = (uint8_t)(p + 1))
        if (W(MGR + p * 0xB400 + 0x10000, -0x4758) != 0) func_80043E84(MGR + p * 0xB400 + 0x520);
}

// collision callback: obj +0 player number, +4 radius, +8 position (+0xC height); ofs is the movement, zeroed when blocked
int func_80076190(uint8_t *self, uint8_t *obj, float *ofs) {
    float p[3], lift[2];
    uint32_t pi, t, top, k, i;
    W(p, 0) = W(obj, 8);
    W(p, 4) = W(obj, 0xC);
    W(p, 8) = W(obj, 0x10);
    pi = B(obj, 0);
    p[0] = p[0] + ofs[0];
    p[1] = p[1] + ofs[1];
    p[2] = p[2] + ofs[2];
    t = B(0x8017D468u + B(MGR + (pi - 1) * 0xB400 + 0x10000, -0x475D) * 0xD8, 0xD2);
    if (t == 1) top = 0x11;
    else if (t == 0 || t == 3) top = 0x13;
    else if (t == 2) top = 0xF;
    else return 0;
    for (k = 0; k != 2; k = (uint8_t)(k + 1)) {
        uint32_t fr = W(self + 0x1EA0, k * 4);
        if (fr <= 0xE) lift[k] = K(0x6708) - (float)(fr << 2);
        else if (fr > 0x4B) lift[k] = ((float)fr - K(0x670C)) * K(0x6710) / K(0x6714);
        else lift[k] = K(0x6718);
        lift[k] = lift[k] * K(0x671C);
    }
    if (p[0] < K(0x6720) && p[2] > K(0x6724)) {
        if (W(self, 0x1EA0) == top || W(self, 0x1EA0) == top + 1) {
            func_80043A90(MGR + pi * 0xB400 - 0x10000 + 0x5120, 1, 0, K(0x6728));
            B(self, 0x1EAA) = 0xB4;
            return 0;
        }
        if (F(obj, 0xC) + F(obj, 4) > lift[0] + K(0x672C)) goto blocked;
    }
    if (p[2] < K(0x6720) && p[0] > K(0x6724)) {
        if (W(self, 0x1EA4) == top || W(self, 0x1EA4) == top + 1) {
            func_80043A90(MGR + pi * 0xB400 - 0x10000 + 0x5120, 1, 0, K(0x6728));
            B(self, 0x1EAB) = 0xB4;
            return 0;
        }
        if (F(obj, 0xC) + F(obj, 4) > lift[1] + K(0x6730)) goto blocked;
    }
    if (B(self, 0xB96) != 2) return 0;
    if (W(MGR + (pi - 1) * 0xB400 + 0x10000, -0x4700) & 0x40000) return 0;
    for (i = 0; i != 0x18; i++) {
        uint8_t *e = self + i * 0xC8;
        float d[3], c[3], q, dist;
        uint32_t step;
        if (W(e, 0xC58) == 0 || W(e, 0xC5C) != 0) continue;
        step = B(e, 0xC60);
        if (step <= 6) {
            float a = (float)step / K(0x6734);
            if (F(obj, 0xC) + F(obj, 4) < fmadds(F(e, 0xC74), a, F(e, 0xC68) * (K(0x6738) - a))) continue;
        } else {
            if (F(obj, 0xC) > F(e, 0xC74) + (F(obj, 4) + F(obj, 4))) continue;
        }
        W(d, 0) = W(obj, 8);
        W(d, 4) = W(obj, 0xC);
        W(d, 8) = W(obj, 0x10);
        d[0] = d[0] - F(e, 0xC70);
        d[2] = d[2] - F(e, 0xC78);
        q = fmadds(ofs[0], ofs[0], ofs[2] * ofs[2]);
        if ((double)q < *(const double *)0x800F6740u) {
            c[0] = d[0];
            c[2] = d[2];
            c[1] = K(0x6718);
        } else {
            float s = fmadds(d[0], ofs[0], d[2] * ofs[2]) / q;
            if (s < K(0x6718)) s = K(0x6718);
            if (s > K(0x6738)) s = K(0x6738);
            c[2] = fmadds(s, ofs[2], d[2]);
            c[1] = K(0x6718);
            c[0] = fmadds(s, ofs[0], d[0]);
        }
        dist = func_800810E4(fmadds(c[0], c[0], c[2] * c[2]));
        if (dist - F(obj, 4) < F(e, 0xC80) * K(0x6728)) {
            func_80043CF4(MGR + pi * 0xB400 - 0x10000 + 0x5120);
            return 0;
        }
    }
    return 0;
blocked:
    ofs[0] = K(0x6718);
    ofs[2] = K(0x6718);
    return 0;
}
}
