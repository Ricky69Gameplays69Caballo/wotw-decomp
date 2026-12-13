// CEnvironment::RenderObjects (0x80033568). Under the environment lighting (0x800B5D58) draws each of the 50
// breakable scenery objects (+0x22AC, 0x1BB0 bytes each; state +0x1BA4, type data +0x1B94). Collapsing objects
// (state 5) swap in the arena's broken model where one applies (arenas 11 / 9 / 7 / 5 with matching types, picked
// by whether the owner +0x1BA5 still holds it) and redraw at their recorded matrix (+0xFD8..+0x1010). Standing and
// shaking objects (1..4, 6, 7, 9..11) take the intact or damaged model, rotate by their angles (+0x1B78) about their
// pivot (+0x1018), scale with their model scale, squashed while growing back (state 2), shrinking (state 9) or
// wobbling (sine table 0x800FB660 by tick +0x1BAD; type 6 wobbles vertically), never below 1e-6 in size, draw at
// their position (+0x1B6C) and record the matrix. Debris objects (8: pieces +0 / count type+0x80; 13: pieces +0x888
// / count type+0x81) draw every piece at its spin (+0x1A40) and position (+0x19B0). Objects in state 6 also update
// their particle burst (0x80079B5C on +0x1058).
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define B(a) (*(volatile uint8_t *)(uint32_t)(a))
#define F(a) (*(volatile float *)(uint32_t)(a))
#define MGR W(0x801A5B44u)
#define K(off) F(0x800F3000u + (off))
#define WOBBLE 0x800FB660u

extern "C" {
void func_800B5D58(void *light);
uint32_t func_800B6CC8(uint32_t scene, const char *name);
void func_800B1F58(uint32_t scene, uint32_t geometry, int alpha);   // PSR_SetObjectAlpha
void func_800B8B68(uint32_t scene, uint32_t geometry);
void func_800045B8(float *m, float *angles, float scale);
void func_80003E88(float *out, float *m);
void func_80003F00(float *out, float *m, uint32_t pivot);
void *func_80082874(void *p, int c, uint32_t n);                // memset
void func_80079B5C(uint32_t burst, int a, float k);
}

static inline float fmadds(float a, float b, float c) {
    float r;
    __asm__("fmadds %0, %1, %2, %3" : "=f"(r) : "f"(a), "f"(b), "f"(c));
    return r;
}

static inline float clamp_size(float s, float lo) {
    if (s < K(0x858)) {
        if (-s < lo)
            s = K(0x874);
    } else if (s < lo) {
        s = K(0x874);
    }
    return s;
}

// Model swap for collapsing objects in some arenas.
static inline void broken_model(uint8_t *env, uint32_t o, uint32_t scene, int arena, int type, uint32_t n1, uint32_t n2) {
    uint32_t m = MGR;
    if (B(W(m + 0x518) + 0x5BD) != arena || B(W(o + 0x1B94) + 0x85) != type)
        return;
    const char *name = W(m + B(o + 0x1BA5) * 0xB400 + 0x8CC8) != 0 ? (const char *)n1 : (const char *)n2;
    uint32_t src = func_800B6CC8(scene, name) * 0x9C + W((uint32_t)env + 0x20F0);
    for (int k = 0; k < 0x9C; k += 4)
        W(o + 0x7EC + k) = W(src + k);
}

static void debris(uint8_t *env, uint32_t o, uint32_t pieces, uint32_t count_off) {
    float axis[3], tmp[3], m[9];
    uint32_t scene = (uint32_t)env + 0x20E8;
    for (uint8_t k = 0; k != B(W(o + 0x1B94) + count_off); k++) {
        uint32_t g = o + pieces + k * 0x9C;
        func_800B1F58(scene, g, B(o + 0x1BAC));
        func_80082874(tmp, 0, 0xC);
        *(volatile float *)&tmp[0] = F(o + 0x1A40 + k * 0xC);
        *(volatile float *)&tmp[2] = F(o + 0x1A48 + k * 0xC);
        for (int j = 0; j < 3; j++)
            *(volatile uint32_t *)&axis[j] = *(volatile uint32_t *)&tmp[j];
        func_800045B8(m, axis, F(W(g) + 0x2C));
        volatile float *M = m;
        F(g + 0x10) = M[0];
        F(g + 0x14) = M[1];
        F(g + 0x18) = M[2];
        F(g + 0x20) = M[3];
        F(g + 0x24) = M[4];
        F(g + 0x28) = M[5];
        F(g + 0x30) = M[6];
        F(g + 0x34) = M[7];
        F(g + 0x38) = M[8];
        F(g + 0x40) = F(o + 0x19B0 + k * 0xC);
        F(g + 0x44) = F(o + 0x19B4 + k * 0xC);
        F(g + 0x48) = F(o + 0x19B8 + k * 0xC);
        func_800B8B68(scene, g);
    }
}

extern "C" void func_80033568(uint8_t *env) {
    float rot[9], ang[3], m4[0x10], m[0x10];
    func_800B5D58((void *)(W(MGR + 0x2D87C) + 0x212C));
    float twenty = K(0x868), step = K(0x86C), base = K(0x870), tiny = K(0x874);
    uint32_t scene = (uint32_t)env + 0x20E8;
    for (int i = 0; i != 50; i++) {
        uint32_t o = (uint32_t)env + 0x22AC + i * 0x1BB0;
        uint8_t st = B(o + 0x1BA4);
        if (st == 5) {
            uint32_t gr = o + 0x750;
            broken_model(env, o, scene, 0xB, 7, 0x800F3814u, 0x800F381Cu);
            broken_model(env, o, scene, 9, 9, 0x800F3824u, 0x800F382Cu);
            broken_model(env, o, scene, 7, 0, 0x800F3834u, 0x800F383Cu);
            broken_model(env, o, scene, 5, 6, 0x800F3844u, 0x800F384Cu);
            if (B(o + 0x1BA4) == 5 && W(W(o + 0x1B94) + 4) != 0)
                gr = o + 0x7EC;
            func_800B1F58(scene, gr, 0x7F);
            float s = F(W(gr) + 0x2C);
            static const uint16_t rows[9] = {0x10, 0x14, 0x18, 0x20, 0x24, 0x28, 0x30, 0x34, 0x38};
            for (int k = 0; k < 9; k++)
                F(gr + rows[k]) = F(o + 0xFC8 + rows[k]) * s;
            F(gr + 0x40) = F(o + 0x1008);
            F(gr + 0x44) = F(o + 0x100C);
            F(gr + 0x48) = F(o + 0x1010);
            func_800B8B68(scene, gr);
        } else if (st == 8) {
            debris(env, o, 0, 0x80);
        } else if (st == 0xD) {
            debris(env, o, 0x888, 0x81);
        } else if ((st >= 1 && st <= 4) || st == 6 || st == 7 || (st >= 9 && st <= 0xB)) {
            int intact;
            if (B(o + 0x1BA7) == 3) {
                intact = B(o + 0x1BA4) == 3 || W(W(o + 0x1B94) + 4) == 0;
            } else {
                uint8_t s2 = B(o + 0x1BA4);
                intact = s2 == 1 || s2 == 7 || s2 == 2 || s2 == 9 || s2 == 3 || s2 == 0xB || W(W(o + 0x1B94) + 4) == 0;
            }
            uint32_t gr = o + (intact ? 0x750 : 0x7EC);
            func_800B1F58(scene, gr, B(o + 0x1BAC));
            for (int j = 0; j < 3; j++)
                *(volatile uint32_t *)&ang[j] = W(o + 0x1B78 + j * 4);
            func_800045B8(rot, ang, K(0x854));
            func_80003E88(m4, rot);
            func_80003F00(m, m4, o + 0x1018);
            float s12 = F(W(gr) + 0x2C);
            float s11 = K(0x854);
            if (B(o + 0x1BA4) == 2) {
                uint8_t t = B(o + 0x1BAD);
                if (t <= 0x13) {
                    s12 = K(0x858);
                } else if (t <= 0x27) {
                    s12 = s12 * (((float)t - twenty) / twenty);
                } else {
                    uint8_t u = t - 0x28;
                    float w = base - (float)u * step;
                    s12 = s12 * fmadds(w, F(WOBBLE + (u % 10) * 0x90), s11);
                }
            }
            if (B(o + 0x1BA4) == 9) {
                float one = K(0x854);
                s12 = s12 * (one - (float)B(o + 0x1BAD) / twenty);
            }
            if (B(W(o + 0x1B94) + 0x7B) == 6) {
                uint8_t t = B(o + 0x1BAD);
                if (t != 0) {
                    float one = K(0x854);
                    float w = base - (float)t * step;
                    s11 = fmadds(w, F(WOBBLE + (t % 10) * 0x90), one);
                }
            }
            s12 = clamp_size(s12, tiny);
            s11 = clamp_size(s11, tiny);
            volatile float *M = m;
            F(gr + 0x10) = M[0] * s12;
            F(gr + 0x14) = M[1] * s12;
            F(gr + 0x18) = M[2] * s12;
            F(gr + 0x20) = M[4] * s12 * s11;
            F(gr + 0x24) = M[5] * s12 * s11;
            F(gr + 0x28) = M[6] * s12 * s11;
            F(gr + 0x30) = M[8] * s12;
            F(gr + 0x34) = M[9] * s12;
            F(gr + 0x38) = M[10] * s12;
            F(gr + 0x40) = F(o + 0x1B6C);
            F(gr + 0x44) = F(o + 0x1B70);
            F(gr + 0x48) = F(o + 0x1B74);
            func_800B8B68(scene, gr);
            float px = F(o + 0x1B6C), py = F(o + 0x1B70), pz = F(o + 0x1B74);
            F(o + 0xFD8) = M[0];
            F(o + 0xFDC) = M[1];
            F(o + 0xFE0) = M[2];
            F(o + 0xFE8) = M[4];
            F(o + 0xFEC) = M[5];
            F(o + 0xFF0) = M[6];
            F(o + 0xFF8) = M[8];
            F(o + 0xFFC) = M[9];
            F(o + 0x1000) = M[10];
            F(o + 0x1008) = px;
            F(o + 0x100C) = py;
            F(o + 0x1010) = pz;
        }
        if (B(o + 0x1BA4) == 6)
            func_80079B5C(o + 0x1058, 0xFF, K(0x854));
    }
    func_800B5D58(0);
}
