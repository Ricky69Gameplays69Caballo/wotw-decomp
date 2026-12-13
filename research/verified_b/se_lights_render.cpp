// Two event helpers between the special-event renders. 0x80072448 draws the three event models (+0x180..+0x182),
// the second and third stretched vertically by +0x188 times their base scale. 0x800724C8 appends the event's
// collision spheres to the caller's list (0x14-byte records: centre, radius, kind byte): the moving object at +0x20
// while its state (+0xF54) is 2, and the fixed obstacle while neither of its gates (+0x183 / +0x185) is open; it
// returns how many it wrote.
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define B(a) (*(volatile uint8_t *)(uint32_t)(a))
#define F(a) (*(volatile float *)(uint32_t)(a))
#define MGR W(0x801A5B44u)
#define K(off) F(0x800F6000u + (off))

extern "C" void func_800B8B68(uint32_t scene, uint32_t geometry);

extern "C" void func_80072448(uint8_t *self) {
    for (int i = 0;; i++) {
        uint32_t off = B(self + 0x180 + i) * 0x9C;
        uint32_t table = W(MGR + 0x1E8);
        uint32_t g = table + off;
        if (i != 0)
            F(g + 0x24) = F(self + 0x188) * F(W(table + off) + 0x2C);
        func_800B8B68(MGR + 0x1E0, g);
        if (i == 2)
            break;
    }
}

extern "C" uint8_t func_800724C8(uint8_t *self, uint8_t *out) {
    uint8_t n = 0;
    if (B(self + 0xF54) == 2) {
        n = 1;
        W(out + 0) = W(self + 0x20);
        W(out + 4) = W(self + 0x24);
        W(out + 8) = W(self + 0x28);
        F(out + 0xC) = K(0x3EC);
        B(out + 0x10) = 0x65;
        out += 0x14;
    }
    if (B(self + 0x185) == 0 && B(self + 0x183) == 0) {
        n++;
        B(out + 0x10) = 0x67;
        F(out + 0) = K(0x3F0);
        F(out + 4) = K(0x3F4);
        F(out + 8) = K(0x3F8);
        F(out + 0xC) = K(0x3FC);
    }
    return n;
}
