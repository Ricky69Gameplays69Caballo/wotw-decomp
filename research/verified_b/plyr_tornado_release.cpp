// CPlayer::TornadoRelease (0x80043814): if the tornado holds the player, restore its rotation, drop it at the given
// point (lifted by the release height and the collision radius), zero the velocities, play the landing anim, put
// back the held object and stop the spin sound.
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define B(a) (*(volatile uint8_t *)(uint32_t)(a))
#define F(a) (*(volatile float *)(uint32_t)(a))
#define MGR W(0x801A5B44u)

struct Vec3 {
    float x, y, z;
};

extern "C" {
void func_80004398(uint32_t rot, float f);
void func_80043924(uint8_t *self);
void func_80035480(uint32_t anim, int id);
uint8_t func_8002B2E8(uint32_t scenery, uint32_t pos, uint32_t dir, int a, int b);
int func_8007B98C(uint32_t audio, uint32_t sound);
void func_8007B9D4(uint32_t audio, uint32_t sound);

void func_80043814(uint8_t *self, Vec3 *v, float f) {
    uint32_t p = (uint32_t)self;
    if (!(W(p + 0xB3E0) & 0x2000))
        return;
    func_80004398(p + 0xB2E8, f);
    float x = v->x;
    F(p + 0xB2F4) = x;
    float r = F(p + 0xAFD0);
    float y = v->y + F(0x800F4744u);
    F(p + 0xB2F8) = y;
    float z = v->z;
    F(p + 0xB300) = x;
    F(p + 0xB304) = y + r;
    F(p + 0xB308) = z;
    F(p + 0xB2FC) = z;
    func_80043924(self);
    W(p + 0xB3E0) &= ~0x2000u;
    func_80035480((uint32_t)self + 0x93C, 0x17);
    uint8_t held = func_8002B2E8(W(MGR + 0x2D878), p + 0xB330, p + 0xB33C, 1, 0);
    uint32_t flags = W(p + 0x8738);
    uint32_t spin = W(p + 0x876C);
    B(p + 0xB3F1) = held;
    W(p + 0x8738) = flags | 0x4000;
    if (spin != 0 && func_8007B98C(W(MGR + 0x2D894), (uint32_t)self + 0x49C) != 0)
        func_8007B9D4(W(MGR + 0x2D894), (uint32_t)self + 0x49C);
}
}
