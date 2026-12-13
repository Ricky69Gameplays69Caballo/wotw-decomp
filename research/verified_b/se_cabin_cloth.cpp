// Cabin special event diving-suit cloth (0x8006C5A8). For each of the two players wearing a suit (record +0xB5C in
// the scenery object W(MGR+0x2D880), from +0xEC, 0xB68 apart) it builds the suit matrix (one of two double-buffered
// matrices at 0x801AB700) from the player's angles, position (+0xB3C) and scale (+0xB60), projects the suit and a
// point ahead along the camera to size its screen-space ripple (tables at 0x80183344 + i * 0x2C), then animates the
// suit mesh held in the per-player state at 0x801A5E18 (0x2C54 each): cross-fading over +0x2C51 frames to the next
// animation (+0x2C4F) when it changes, otherwise playing the current one (+0x2C4E), and finally skins the mesh with
// the mesh helpers and flips the buffer (+0x2C50).
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define H(a) (*(volatile uint16_t *)(uint32_t)(a))
#define B(a) (*(volatile uint8_t *)(uint32_t)(a))
#define F(a) (*(volatile float *)(uint32_t)(a))
#define MGR W(0x801A5B44u)
#define K(off) F(0x800F5000u + (off))
#define SUIT 0x801A5E18u

extern "C" {
void func_80003A0C(uint32_t m, uint32_t angles);
void func_80003918(float *out, uint32_t m, float *v);
void func_800B0914(void *out, uint32_t mesh, int anim, void *params);
void func_800AF534(void *a, void *b);
void func_800B08EC(uint32_t shadow, uint32_t mesh, void *a, int b);
void func_800B0B48(float a, float b, float c, float d);
void func_800B0B90(int i, float a, float b, float c, float d, float e, float f);
void func_800B0BDC(uint32_t shadow, uint32_t mesh, uint32_t mtx);
}

static inline float fmadds(float a, float b, float c) {
    float r;
    __asm__("fmadds %0, %1, %2, %3" : "=f"(r) : "f"(a), "f"(b), "f"(c));
    return r;
}

extern "C" void func_8006C5A8(void) {
    uint32_t fr[0x38];
    volatile uint8_t *sp = (volatile uint8_t *)fr - 8;   // sp + 8 .. sp + 0xE4 like the original frame
#define SF(o) (*(volatile float *)(sp + (o)))
#define SW(o) (*(volatile uint32_t *)(sp + (o)))
#define SH(o) (*(volatile uint16_t *)(sp + (o)))
#define SP(o) ((void *)(sp + (o)))
    SW(0x38) = W(0x800F5FBCu);
    SW(0x3C) = W(0x800F5FC0u);
    SW(0x40) = W(0x800F5FC4u);
    float ahead = K(0xFC8);
    uint32_t obj = W(MGR + 0x2D880);
    if (W(obj + 0xE4) != 0)
        return;
    float zero = K(0xFCC), one = K(0xFD0);
    for (uint8_t i = 0; i != 2; i++) {
        uint32_t rec = obj + 0xEC + i * 0xB68;
        if (B(rec + 0xB5C) != 1)
            continue;
        uint32_t o = i * 0x2C54;
        uint32_t st = SUIT + o;
        uint32_t m = 0x801AB700u + B(st + 0x2C50) * 0x40 + i * 0x80;
        func_80003A0C(m, rec + 0xB48);
        F(m + 0x38) = zero;
        F(m + 0x34) = zero;
        F(m + 0x30) = zero;
        F(m + 0x3C) = one;
        func_80003918((float *)SP(0x28), m, (float *)SP(0x38));
        F(m + 0x30) = F(rec + 0xB3C);
        F(m + 0x34) = F(rec + 0xB40);
        F(m + 0x38) = F(rec + 0xB44);
        static const uint8_t cells[9] = {0, 4, 8, 0x10, 0x14, 0x18, 0x20, 0x24, 0x28};
        for (int k = 0; k < 9; k++)
            F(m + cells[k]) = F(m + cells[k]) * F(rec + 0xB60);
        SF(8) = F(m + 0x30) + SF(0x28);
        SF(0xC) = F(m + 0x34) + SF(0x2C);
        SF(0x10) = F(m + 0x38) + SF(0x30);
        func_80003918((float *)SP(0xA8), MGR + 0x270, (float *)SP(8));
        SF(8) = SF(0xA8);
        SF(0xC) = SF(0xAC);
        SF(0x10) = SF(0xB0);
        uint32_t cam = MGR + 0x2D878;
        SF(0x18) = fmadds(F(W(cam) + 0x2AC), ahead, F(m + 0x30) + SF(0x28));
        SF(0x1C) = fmadds(F(W(cam) + 0x2BC), ahead, F(m + 0x34) + SF(0x2C));
        SF(0x20) = fmadds(F(W(cam) + 0x2CC), ahead, F(m + 0x38) + SF(0x30));
        func_80003918((float *)SP(0xA8), MGR + 0x270, (float *)SP(0x18));
        float sx = SF(8), sy = SF(0xC);
        float far = SF(0xA8);
        float half = K(0xFD8), width = K(0xFE0), aspect = K(0xFE4);
        float size = K(0xFD4) / __builtin_fabsf(far - sx);
        SF(0x20) = SF(0xB0);
        SF(0x1C) = SF(0xAC);
        SF(0x18) = far;
        uint32_t t = 0x80183344u + i * 0x2C;
        float px = size * K(0xFDC);
        F(t + 0x1C) = size;
        float py = px * aspect / width;
        px = px / width;
        F(t + 0x14) = fmadds(half - sx, px, half);
        F(t + 0x18) = fmadds(half - sy, py, half);
        F(t + 0x20) = size * aspect;
        uint32_t cur, prev;
        if (B(st + 0x2C50) == 0) {
            prev = st;
            cur = st + 0x1C0;
        } else {
            cur = st;
            prev = st + 0x1C0;
        }
        uint32_t mesh = st + 0xBF0;
        uint8_t from = B(st + 0x2C4E), to = B(st + 0x2C4F);
        if (from != to) {
            uint32_t frame = H(st + 0xB9C);
            SH(0x4C) = 0xFFFF;
            SH(0x4E) = 0;
            SF(0x50) = zero;
            SF(0x48) = (float)frame;
            func_800B0914(SP(0xB8), mesh, B(st + 0x2C44 + to), SP(0x48));
            float blend = one / (float)(uint32_t)B(st + 0x2C51);
            SW(0x58) = cur;
            SW(0x5C) = SW(0xB8);
            SW(0x60) = W(st + 0x2C34);
            SW(0x64) = W(st + 0x2C38);
            SW(0x68) = W(st + 0x2C3C);
            SW(0x6C) = SW(0xC0);
            SW(0x74) = SW(0xC8);
            SW(0x70) = SW(0xC4);
            SW(0x80) = prev;
            SH(0x7C) = SH(0xDC);
            SF(0x78) = blend;
            func_800AF534(SP(0x80), SP(0x58));
            W(st + 0x2C34) = SW(0x88);
            W(st + 0x2C3C) = SW(0x90);
            W(st + 0x2C38) = SW(0x8C);
            uint8_t left = B(st + 0x2C51) - 1;
            B(st + 0x2C51) = left;
            if (left == 0)
                B(st + 0x2C4E) = B(st + 0x2C4F);
        } else {
            W(st + 0xB80) = m;
            SH(0x4C) = H(st + 0xB9C);
            SH(0x4E) = H(st + 0xB9E);
            SF(0x50) = F(st + 0xB98);
            SW(0x80) = prev;
            SF(0x48) = zero;
            func_800B0914(SP(0x58), mesh, B(st + 0x2C44 + from), SP(0x48));
            func_800AF534(SP(0x80), SP(0x58));
            W(st + 0x2C34) = SW(0x88);
            W(st + 0x2C3C) = SW(0x90);
            W(st + 0x2C38) = SW(0x8C);
        }
        func_800B08EC(st + 0x380, mesh, SP(0x80), H(st + 0xBA2));
        func_800B0B48(F(0x80174D44u), F(0x80174D48u), F(0x80174D4Cu), one);
        func_800B0B90(0, F(0x80174D50u), F(0x80174D54u), F(0x80174D58u), F(0x80174D5Cu), F(0x80174D60u),
                      F(0x80174D64u));
        float z = K(0xFCC);
        func_800B0B90(1, z, z, z, z, z, K(0xFD0));
        func_800B0BDC(st + 0x380, mesh, st + 0xB80);
        B(st + 0x2C50) = B(st + 0x2C50) == 1 ? 0 : 1;
    }
}
