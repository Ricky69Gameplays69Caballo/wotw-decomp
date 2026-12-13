// CCabinSE::LoadAndInitialiseData (0x80069C2C). Looks up the cabin geometry by name (nine pieces at +0x1D9, nine
// objects of 0x24 bytes from the name table 0x8018320C, four more from 0x8018329C), clears the scroll amounts, sets
// up the cabin light (+0x1E4) and copies five particle geometries (0x9C bytes each) into each of the four particle
// sets, then loads the cabin model file.
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define H(a) (*(volatile uint16_t *)(uint32_t)(a))
#define B(a) (*(volatile uint8_t *)(uint32_t)(a))
#define F(a) (*(volatile float *)(uint32_t)(a))
#define MGR W(0x801A5B44u)
#define K(off) F(0x800F5000u + (off))

extern "C" {
int func_800B6CC8(uint32_t scene, const char *name);                    // geometry index by name
void func_800B5BCC(uint8_t *light, int v);
void func_800B5B6C(uint8_t *light, float a, float b, float c);
void func_800B5C08(uint8_t *light, int v, float a, float b, float c, float d, float e, float f);
int func_8000C314(uint8_t *bad, const char *name);                    // APP_LoadBAD
}

static inline uint32_t geometry(const char *name) {
    return W(MGR + 0x1E8) + func_800B6CC8(MGR + 0x1E0, name) * 0x9C;
}

extern "C" void LoadAndInitialiseData__8CCabinSE(uint8_t *self) {
    for (int k = 0; k < 9; k++)
        B(self + 0x1D9 + k) = func_800B6CC8(MGR + 0x1E0, (const char *)(0x800F5D4Cu + k * 8));
    for (uint8_t k = 0; k != 5; k++)
        H(self + 0x2DE + k * 2) = 0;
    for (uint8_t k = 0; k != 9; k++)
        B(self + 0x1C + k * 0x24) = func_800B6CC8(MGR + 0x1E0, (const char *)W(0x8018320Cu + k * 4));
    for (uint8_t k = 0; k != 4; k++)
        B(self + 0x160 + k * 0x24) = func_800B6CC8(MGR + 0x1E0, (const char *)W(0x8018329Cu + k * 4));
    H(self + 0x2DC) = 0;
    func_800B5BCC(self + 0x1E4, 1);
    func_800B5B6C(self + 0x1E4, K(0xDA8), K(0xDA8), K(0xDAC));
    func_800B5C08(self + 0x1E4, 0, K(0xDB0), K(0xDB4), K(0xDB8), K(0xDBC), K(0xDC0), K(0xDC4));
    static const uint16_t slot[5] = {0xC3C, 0xD08, 0xDD4, 0xEA0, 0xF6C};
    for (uint8_t s = 0; s <= 3; s++)
        for (int j = 0; j < 5; j++) {
            uint32_t src = geometry((const char *)(0x800F5CE4u + j * 8));
            uint8_t *dst = self + s * 0x3FC + slot[j];
            for (int k = 0; k < 0x9C; k += 4)
                W(dst + k) = W(src + k);
        }
    func_8000C314(self + 0xB78, (const char *)0x800F5D94u);
    W(self + 0x2F4) = 1;
}
