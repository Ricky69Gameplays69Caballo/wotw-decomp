// CEnvironment::ActivateObject (0x80030768): claims the first free breakable-scenery slot (+0x22AC, 0x1BB0 bytes,
// state +0x1BA4 == 0) for an object of the given type, owner / mode +0x1BA7, position and optional angles; picks its
// definition (+0x1B90) from the mode's table (0x6C bytes per type at +0x58B10 / +0x58F48 / +0x59380 / +0x5959C /
// +0x597B8) and its type data (+0x1B94, 0x88 bytes per kind at W(+0x58B0C)); asks the camera whether it is visible
// (0x8002B2E8, solid or kind-9 objects only); starts it standing (1), growing (2, with the appear sound 0x27) or
// placed (3); plays the mode's spawn sound; raises it by the kind's height; copies its intact, damaged and debris
// models (0x9C bytes each from the geometry table +0x20F0); builds its rotation matrix (+0x1018), registers its
// collision (0x80030578) and resets its particle burst (+0x1058). Returns the slot index or -1.
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define B(a) (*(volatile uint8_t *)(uint32_t)(a))
#define SB(a) (*(volatile int8_t *)(uint32_t)(a))
#define F(a) (*(volatile float *)(uint32_t)(a))
#define MGR W(0x801A5B44u)
#define K(off) F(0x800F0000u + (off))

struct Vec3F {
    float x, y, z;
};

extern "C" {
uint8_t func_8002B2E8(uint32_t cam, void *a, void *b, int c, int d);
void func_8004DFCC(uint32_t sfx, int id, void *pos, int a, int b, int c, int d, float vol);
void func_8007B844(void *snd, uint32_t bank, int id);
void func_8007C2F0(void *snd);
void *func_80082874(void *p, int c, uint32_t n);                // memset
void func_800045B8(float *m, float *angles, float scale);
void func_80003E88(uint32_t out, float *m);
void func_80030578(uint8_t *env, uint32_t obj, uint32_t pos, float *angles);
void func_80079674(uint32_t burst, int n, float a, float b, float c);

static inline void copy_model(uint32_t dst, uint8_t *env, uint32_t index) {
    uint32_t src = index * 0x9C + W((uint32_t)env + 0x20F0);
    for (int k = 0; k < 0x9C; k += 4)
        W(dst + k) = W(src + k);
}

int ActivateObject__12CEnvironmentUcUcP5Vec3FT3PFP5Vec3F_vUc(uint8_t *env, uint8_t type, uint8_t mode, Vec3F *pos,
                                                            Vec3F *rot, void (*callback)(Vec3F *), uint8_t state) {
    uint32_t e = (uint32_t)env, t = e + type * 0x6C;
    float one = K(0x3724);
    int slot = -1;
    for (uint8_t i = 0; i != 50; i++) {
        uint32_t o = e + 0x22AC + i * 0x1BB0;
        if (B(o + 0x1BA4) != 0)
            continue;
        uint32_t at = o + 0x1B6C;
        slot = (int8_t)i;
        B(o + 0x1BA7) = mode;
        volatile uint32_t *pw = (volatile uint32_t *)pos;
        W(o + 0x1B6C) = pw[0];
        W(o + 0x1B70) = pw[1];
        W(o + 0x1B74) = pw[2];
        F(o + 0x1B78) = one;
        F(o + 0x1B7C) = one;
        F(o + 0x1B80) = one;
        if (rot != 0) {
            volatile uint32_t *rw = (volatile uint32_t *)rot;
            W(o + 0x1B78) = rw[0];
            W(o + 0x1B80) = rw[2];
            W(o + 0x1B7C) = rw[1];
        }
        B(o + 0x1BAB) = 0;
        B(o + 0x1BAA) = 0x63;
        uint8_t m = B(o + 0x1BA7);
        B(o + 0x1BA8) = type;
        W(o + 0x1B98) = (uint32_t)callback;
        B(o + 0x1BA6) = 0;
        W(o + 0x1BA0) = 0;
        switch (m) {
        case 0: W(o + 0x1B90) = t + 0x58B10; break;
        case 1: W(o + 0x1B90) = t + 0x58F48; break;
        case 2: W(o + 0x1B90) = t + 0x59380; break;
        case 3: W(o + 0x1B90) = t + 0x5959C; break;
        case 4: W(o + 0x1B90) = t + 0x597B8; break;
        }
        uint32_t td = W(e + 0x58B0C) + B(W(o + 0x1B90) + 0x68) * 0x88;
        W(o + 0x1B94) = td;
        if (W(td + 0x70) != 0 || B(td + 0x7B) == 9)
            B(o + 0x1BAE) = func_8002B2E8(W(MGR + 0x2D878), (void *)at, (void *)at, 1, 0);
        else
            B(o + 0x1BAE) = 0xC7;
        if (state == 1) {
            B(o + 0x1BA4) = state;
            B(o + 0x1BAC) = 0;
        } else if (state == 2) {
            B(o + 0x1BAD) = 0;
            B(o + 0x1BAC) = 0x7F;
            B(o + 0x1BA4) = state;
            if (W(W(o + 0x1B94) + 0x70) != 0)
                func_8004DFCC(W(MGR + 0x2D888), 0x27, pos, 0, 0, 2, 0, K(0x3728));
            else
                func_8004DFCC(W(MGR + 0x2D888), 0x27, pos, 0, 0, 0, 0, K(0x3728));
        } else {
            B(o + 0x1BA4) = 3;
            B(o + 0x1BAC) = 0x7F;
        }
        uint8_t snd[8];
        uint8_t m2 = B(o + 0x1BA7);
        if (m2 == 2) {
            if (B(W(o + 0x1B94) + 0x7B) == 6) {
                func_8007B844(snd, W(MGR + 0x2D894), 0x10);
                func_8007C2F0(snd);
            }
        } else if (m2 != 3) {
            func_8007B844(snd, W(MGR + 0x2D894), 0xB);
            func_8007C2F0(snd);
        }
        td = W(o + 0x1B94);
        F(o + 0x1B70) = F(o + 0x1B70) + (float)SB(td + 0x7D);
        copy_model(o + 0x750, env, W(W(o + 0x1B90)));
        int damaged = W(W(o + 0x1B90) + 4);
        if (damaged != -1)
            copy_model(o + 0x7EC, env, damaged);
        for (uint8_t k = 0; k != B(W(o + 0x1B94) + 0x80); k++)
            copy_model(o + k * 0x9C, env, W(W(o + 0x1B90) + 8 + k * 4));
        for (uint8_t k = 0; k != B(W(o + 0x1B94) + 0x81); k++)
            copy_model(o + 0x888 + k * 0x9C, env, W(W(o + 0x1B90) + 0x38 + k * 4));
        float ang[3], tmp[3], mat[12];
        func_80082874(tmp, 0, 0xC);
        volatile uint32_t *tw = (volatile uint32_t *)tmp, *aw = (volatile uint32_t *)ang;
        if (rot != 0) {
            volatile uint32_t *rw = (volatile uint32_t *)rot;
            tw[0] = rw[0];
            tw[1] = rw[1];
            tw[2] = rw[2];
        }
        aw[0] = tw[0];
        aw[1] = tw[1];
        aw[2] = tw[2];
        func_800045B8(mat, ang, K(0x3728));
        func_80003E88(o + 0x1018, mat);
        func_80030578(env, o, at, tmp);
        func_80079674(o + 0x1058, 4, (float)B(W(o + 0x1B94) + 0x7C), K(0x3740), K(0x3744));
        break;
    }
    return slot;
}
}
