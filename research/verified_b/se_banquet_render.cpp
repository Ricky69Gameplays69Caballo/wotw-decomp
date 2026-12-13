// Banquet special event render (0x800674AC). While the cloth is active (+0x30AC) it fills the next of two
// double-buffered identity matrices (0x801A5D00 + i * 0x40), animates the cloth mesh (+8) and its shadow (+0x2394)
// through the mesh helpers and flips the buffer. While the hazard flies (+0x30D4) it draws the target model (+4)
// at its scale and position, and the hazard model (+5) stretched along its flight segment (+0x30DC -> +0x30E8)
// with a basis built from the direction, at half transparency. The locals share one frame like the original.
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define H(a) (*(volatile uint16_t *)(uint32_t)(a))
#define B(a) (*(volatile uint8_t *)(uint32_t)(a))
#define F(a) (*(volatile float *)(uint32_t)(a))
#define MGR W(0x801A5B44u)
#define K(off) F(0x800F5000u + (off))

extern "C" {
void func_800B0914(void *out, uint8_t *mesh, int a, void *params);
void func_800AF534(void *a, void *b);
void func_800B08EC(uint8_t *shadow, uint8_t *mesh, void *a, int b);
void func_800B0AB8(void *out, uint8_t *mesh, int a, int b);
void func_80003918(uint8_t *a, uint8_t *b, float *c);
void func_800B0B48(float a, float b, float c, float d);
void func_800B0B90(int i, float a, float b, float c, float d, float e, float f);
void func_800B0BDC(uint8_t *shadow, uint8_t *mesh, uint8_t *mtx);
void *func_80082874(void *p, int c, uint32_t n);                       // memset
void func_800B8B68(uint32_t scene, uint32_t geometry);
float func_800037C0(float *v);                                         // vector length
void func_800038C0(float *out, float *a, float *b);                    // cross product
void func_800037F8(float *v);                                          // normalise
void func_80003F00(uint32_t dst, void *a, void *b);
void func_800B1F58(uint32_t scene, uint32_t geometry, int alpha);
}

extern "C" void func_800674AC(uint8_t *self) {
    uint32_t frame[0x31];       // mirrors sp+8 .. sp+0xCC
    volatile uint8_t *fr = (volatile uint8_t *)frame;
#define FF(o) (*(volatile float *)(fr + (o) - 8))
#define FH(o) (*(volatile uint16_t *)(fr + (o) - 8))
#define FW(o) (*(volatile uint32_t *)(fr + (o) - 8))
#define FP(o) ((void *)(fr + (o) - 8))
    if (W(self + 0x30AC) != 0) {
        float one = K(0xACC), zero = K(0xAD0);
        uint32_t m = 0x801A5D00u + B(self + 0x3094) * 0x40;
        for (int k = 0; k < 16; k++)
            F(m + k * 4) = (k % 5 == 0) ? one : zero;
        W(self + 0x204C) = m;
        FH(0xC) = H(self + 0x2068);
        FF(0x10) = F(self + 0x2064);
        FH(0xE) = H(self + 0x206A);
        FW(0x40) = (uint32_t)(self + 0x20BC);
        FF(8) = zero;
        func_800B0914(FP(0x18), self + 8, B(self + 0x206D), FP(8));
        func_800AF534(FP(0x40), FP(0x18));
        func_800B08EC(self + 0x2394, self + 8, FP(0x40), H(self + 0x206E));
        func_800B0AB8(FP(0x78), self + 8, H(self + 0x206E), 9);
        for (int k = 0; k < 3; k++)
            FW(0x68 + k * 4) = FW(0x78 + k * 4);
        func_80003918(self + 0x30A0, self + 0x25D4, (float *)FP(0x68));
        float s = K(0xAD4);
        func_800B0B48(s, s, s, one);
        func_800B0B90(0, K(0xAD4), K(0xAD4), K(0xAD4), zero, K(0xAD8), zero);
        func_800B0B90(1, K(0xAD4), K(0xAD4), K(0xAD4), zero, K(0xAD8), zero);
        func_800B0BDC(self + 0x2394, self + 8, self + 0x204C);
        B(self + 0x3094) = B(self + 0x3094) == 1 ? 0 : 1;
    }
    if (B(self + 0x30D4) == 0)
        return;
    func_80082874(FP(8), 0, 0x40);
    float one = K(0xACC);
    FF(0x44) = one;
    FF(8) = one;
    FF(0x1C) = one;
    FF(0x30) = one;
    for (int k = 0; k < 0x40; k += 4)
        FW(0x88 + k) = FW(8 + k);
    uint16_t spin = H(0x80183170u) + 1;
    H(0x80183170u) = spin;
    if (spin == 0x168)
        H(0x80183170u) = 0;
    uint32_t g = W(MGR + 0x1E8) + B(self + 4) * 0x9C;
    float sc = F(W(g) + 0x2C);
    F(g + 0x10) = F(self + 0x310C) * sc;
    F(g + 0x24) = F(self + 0x310C) * sc;
    F(g + 0x38) = F(self + 0x310C) * sc;
    F(g + 0x40) = F(self + 0x30F4);
    F(g + 0x44) = F(self + 0x30F8);
    F(g + 0x48) = F(self + 0x30FC);
    func_800B8B68(MGR + 0x1E0, g);
    uint32_t g2 = W(MGR + 0x1E8) + B(self + 5) * 0x9C;
    uint32_t hdr = W(g2);
    FF(0x48) = F(self + 0x30E8) - F(self + 0x30DC);
    FF(0x4C) = F(self + 0x30EC) - F(self + 0x30E0);
    FF(0x50) = F(self + 0x30F0) - F(self + 0x30E4);
    float base = F(hdr + 0x2C);
    float size = (F(hdr + 0x10) - F(hdr + 0)) * base;
    float len = func_800037C0((float *)FP(0x48));
    float zero = K(0xAD0);
    if (len == zero)
        return;
    float stretch = (base * len) / size;
    FF(0x60) = zero;
    FF(0x5C) = K(0xACC);
    FF(0x58) = zero;
    FF(0x30) = base;
    FF(0x1C) = base;
    FF(8) = stretch;
    FF(0x50) = FF(0x50) / len;
    FF(0x48) = FF(0x48) / len;
    FF(0x4C) = FF(0x4C) / len;
    FF(0x38) = len * K(0xADC);
    func_800038C0((float *)FP(0x68), (float *)FP(0x48), (float *)FP(0x58));
    func_800038C0((float *)FP(0x58), (float *)FP(0x68), (float *)FP(0x48));
    func_800037F8((float *)FP(0x58));
    func_800037F8((float *)FP(0x68));
    for (int k = 0; k < 3; k++) {
        FW(0x98 + k * 4) = FW(0x58 + k * 4);
        FW(0xA8 + k * 4) = FW(0x68 + k * 4);
        FW(0x88 + k * 4) = FW(0x48 + k * 4);
    }
    func_80003F00(g2 + 0x10, FP(8), FP(0x88));
    F(g2 + 0x40) = F(g2 + 0x40) + F(self + 0x30E8);
    F(g2 + 0x44) = F(g2 + 0x44) + F(self + 0x30EC);
    F(g2 + 0x48) = F(g2 + 0x48) + F(self + 0x30F0);
    func_800B1F58(MGR + 0x1E0, g2, 0x3F);
    func_800B8B68(MGR + 0x1E0, g2);
}
