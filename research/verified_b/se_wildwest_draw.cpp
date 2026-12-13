// SpecialEvents/SE_WildWest: twister render (0x80078F90, func_80078F90). While the twister runs it submits two pairs of
// cloud layers (rotated by this+0xC3C / this+0xC40, stretched by this+0xC48) around its position and the five orbiting
// debris pieces (records of 0x14 at this+0xC5C: height, radius, orbit / tumble angles, geometry id). During the warning
// and the early run a dust billboard faces the camera (alpha ramps in / out); finally the windmill parts are drawn.
#include <stdint.h>
extern "C" {

void func_800B8B68(uint8_t *list, uint8_t *geo);                        // submit the model
void func_800B1F58(uint8_t *list, uint8_t *geo, uint32_t alpha);       // PSR_SetObjectAlpha
void func_800B5D58(uint8_t *light);                                     // select the lighting set
void func_800037F8(float *v);                                           // MATHS_VectorNormalise
void func_800038C0(float *out, float *a, float *b);                     // MATHS_VectorCrossProduct

#define MGR (*(uint8_t **)0x801A5B44u)
#define B(p, o) (*(uint8_t *)((uint8_t *)(p) + (o)))
#define H(p, o) (*(uint16_t *)((uint8_t *)(p) + (o)))
#define W(p, o) (*(uint32_t *)((uint8_t *)(p) + (o)))
#define F(p, o) (*(float *)((uint8_t *)(p) + (o)))
#define K(a) (*(const float *)(0x800F0000u + (a)))
#define GEOLIST (MGR + 0x1E0)
#define CAMOBJ ((uint8_t *)W(MGR + 0x30000, -0x2788))
#define SIN_T ((const float *)0x800FB660u)
#define COS_T ((const float *)0x800FBC00u)

static inline float fmadds(float a, float b, float c) {
    float r;
    __asm__("fmadds %0,%1,%2,%3" : "=f"(r) : "f"(a), "f"(b), "f"(c));
    return r;
}

static inline uint8_t *geo(uint32_t id) {
    return (uint8_t *)W(MGR, 0x1E8) + id * 0x9C;
}

static inline void yaw(uint8_t *g, uint32_t ang, float s) {
    F(g, 0x10) = COS_T[ang] * s;
    F(g, 0x18) = -SIN_T[ang] * s;
    F(g, 0x30) = SIN_T[ang] * s;
    F(g, 0x38) = COS_T[ang] * s;
}

void func_80078F90(uint8_t *self) {
    float fwd[3], side[3], up[3];
    uint32_t j, st;
    if (B(self, 0xC4) == 2) {
        for (j = 1; j != 3; j = (uint8_t)(j + 1)) {
            uint8_t *g = geo(B(self + 0x40, j));
            float s = F((uint8_t *)W(g, 0), 0x2C);
            yaw(g, W(self, 0xC3C), s);
            F(g, 0x24) = F(self + 0xC48, j * 4) * s;
            F(g, 0x40) = F(self, 0xC08) + F(self, 0xC20);
            F(g, 0x44) = F(self, 0xC0C);
            F(g, 0x48) = F(self, 0xC10) + F(self, 0xC28);
            func_800B8B68(GEOLIST, g);
            g = geo(B(self + 0x43, j));
            s = F((uint8_t *)W(g, 0), 0x2C);
            yaw(g, W(self, 0xC40), s);
            F(g, 0x40) = F(self, 0xC08) + F(self, 0xC20);
            F(g, 0x44) = F(self, 0xC0C);
            F(g, 0x48) = F(self, 0xC10) + F(self, 0xC28);
            func_800B8B68(GEOLIST, g);
        }
        for (j = 0; j != 5; j = (uint8_t)(j + 1)) {
            uint8_t *r = self + j * 0x14, *g = geo(B(r, 0xC6E));
            float s = F((uint8_t *)W(g, 0), 0x2C), rad = F(r, 0xC60);
            float ca = COS_T[H(r, 0xC66)], cb = COS_T[H(r, 0xC64)], sa = SIN_T[H(r, 0xC66)], sb = SIN_T[H(r, 0xC64)];
            float cx, cy, sx, sy;
            F(g, 0x40) = fmadds(ca * cb, rad, F(self, 0xC08));
            F(g, 0x44) = fmadds(ca * sb, F(r, 0xC60), F(r, 0xC5C));
            F(g, 0x48) = fmadds(sa * cb, F(r, 0xC60), F(self, 0xC10));
            cx = COS_T[H(r, 0xC68)];
            cy = COS_T[H(r, 0xC6A)];
            sy = SIN_T[H(r, 0xC6A)];
            sx = SIN_T[H(r, 0xC68)];
            F(g, 0x28) = K(0x6980);
            F(g, 0x10) = cx * cy * s;
            F(g, 0x14) = -cx * sy * s;
            F(g, 0x18) = -sx * s;
            F(g, 0x20) = sy * s;
            F(g, 0x24) = cy * s;
            F(g, 0x30) = sx * cy * s;
            F(g, 0x34) = -sx * sy * s;
            F(g, 0x38) = cx * s;
            func_800B8B68(GEOLIST, g);
        }
    }
    st = B(self, 0xC4);
    if (st == 1 || (st == 2 && F(self, 0xC38) <= K(0x6984))) {
        uint8_t *g = geo(B(self, 0x48));
        float s = F((uint8_t *)W(g, 0), 0x2C);
        uint32_t alpha;
        fwd[0] = F(CAMOBJ, 0x2F8) - F(CAMOBJ, 0x2EC);
        fwd[1] = F(CAMOBJ, 0x2FC) - F(CAMOBJ, 0x2F0);
        fwd[2] = F(CAMOBJ, 0x300) - F(CAMOBJ, 0x2F4);
        func_800037F8(fwd);
        func_800038C0(side, fwd, (float *)(CAMOBJ + 0x304));
        func_800037F8(side);
        func_800038C0(up, side, fwd);
        func_800037F8(up);
        F(g, 0x10) = -side[0] * s;
        F(g, 0x14) = -side[1] * s;
        F(g, 0x18) = -side[2] * s;
        F(g, 0x20) = up[0] * s;
        F(g, 0x24) = up[1] * s;
        F(g, 0x28) = up[2] * s;
        F(g, 0x30) = fwd[0] * s;
        F(g, 0x34) = fwd[1] * s;
        F(g, 0x38) = fwd[2] * s;
        F(g, 0x40) = fmadds(fwd[0], K(0x6988), F(CAMOBJ, 0x2F8));
        F(g, 0x44) = fmadds(fwd[1], K(0x6988), F(CAMOBJ, 0x2FC));
        F(g, 0x48) = fmadds(fwd[2], K(0x6988), F(CAMOBJ, 0x300));
        if (B(self, 0xC4) == 1) {
            uint32_t x = (W(self, 0x80) * 127u) >> 2;
            alpha = ((uint32_t)(((uint64_t)x * 0x16C16C17u) >> 32) >> 2) & 0xFF;
        } else if (F(self, 0xC38) < K(0x698C)) {
            alpha = 0x7F;
        } else {
            alpha = (uint8_t)(int)((K(0x6984) - F(self, 0xC38)) * K(0x6990) / K(0x6994));
        }
        func_800B1F58(GEOLIST, g, alpha);
        func_800B8B68(GEOLIST, g);
    }
    func_800B5D58((uint8_t *)W(MGR + 0x30000, -0x2784) + 0x212C);
    for (j = 0; j != 2; j = (uint8_t)(j + 1)) {
        uint8_t *g = geo(B(self + 0x46, j));
        if (j == 1) {
            float s = F((uint8_t *)W(g, 0), 0x2C);
            int32_t a = (int16_t)H(self, 0x4A);
            W(g, 0x14) = W(0x800F6980u, 0);
            F(g, 0x10) = COS_T[a] * s;
            W(g, 0x20) = W(0x800F6980u, 0);
            F(g, 0x24) = s;
            W(g, 0x28) = W(0x800F6980u, 0);
            F(g, 0x18) = -SIN_T[a] * s;
            W(g, 0x34) = W(0x800F6980u, 0);
            F(g, 0x30) = SIN_T[a] * s;
            F(g, 0x38) = COS_T[a] * s;
        }
        W(g, 0x40) = W(0x800F6998u, 0);
        W(g, 0x44) = W(0x800F699Cu, 0);
        F(g, 0x48) = K(0x69A0);
        func_800B8B68(GEOLIST, g);
    }
    func_800B5D58(0);
}
}
