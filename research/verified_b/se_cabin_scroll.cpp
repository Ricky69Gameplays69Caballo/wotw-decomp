// Cabin special event: texture scrolling (0x8006A8AC) and wall hit (0x8006AC60).
// The scroll adds half of a pending amount to the v coordinates of the vertices of a geometry (scene geometry table
// W(MGR+0x1E8), records of 0x9C) and clears it: five door pieces (geometry +0x1DD + k, amount +0x2DE + k * 2) and
// the two roof pieces (+0x1D9 / +0x1DA, amount +0x2DC); outside the full reset only amounts at their end positions
// are applied. The wall hit catches an airborne object inside the wall band while the event is active: the player
// is knocked down, flagged as hit, given a random reaction and thrown away from the camera.
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define H(a) (*(volatile uint16_t *)(uint32_t)(a))
#define B(a) (*(volatile uint8_t *)(uint32_t)(a))
#define F(a) (*(volatile float *)(uint32_t)(a))
#define MGR W(0x801A5B44u)
#define K(off) F(0x800F5000u + (off))
#define NONE 0xC7

extern "C" {
void func_800B1B00(uint32_t geometry, void *it, int kind);             // token iterator: first
int func_800B1EC4(void *it);                                           // token iterator: next
void func_8003B8C8(uint32_t player, int a, int b, int c, int d);
void func_8003D410(uint32_t p);
int func_80004C18(int lo, int hi);                                     // DUN_RandomNumber
void func_8002B37C(uint32_t camera, int effect);
void func_80003A0C(uint8_t *dst, float *dir);
void func_80037D78(uint32_t player, uint32_t from, float k);
}

struct Iter {
    uint8_t state[0x34];
    uint32_t count;
    uint8_t *uv;
};

// Returns the iterator's last result (0) like the original, which stores it as the cleared amount.
static int scroll(Iter &it, uint32_t geo, uint32_t amount) {
    func_800B1B00(W(MGR + 0x1E8) + B(geo) * 0x9C, &it, 4);
    int r;
    while ((r = func_800B1EC4(&it)) != 0) {
        uint32_t n = *(volatile uint32_t *)&it.count;
        uint8_t *uv = *(uint8_t *volatile *)&it.uv;
        for (uint16_t i = 0; i < n; i++, uv += 4)
            H(uv + 2) = H(uv + 2) + (H(amount) >> 1);
    }
    return r;
}

extern "C" void func_8006A8AC(uint8_t *self, int partial) {
    Iter it;
    if (partial != 0) {
        for (uint16_t k = 0; k != 5; k++) {
            int ready = (k == 2 && H(self + 0x2E2) == 0x6000) || (k == 3 && H(self + 0x2E4) == 0x2000) ||
                        H(self + 0x2DE + k * 2) == 0x5000;
            if (ready)
                H(self + 0x2DE + k * 2) = scroll(it, (uint32_t)(self + 0x1DD + k), (uint32_t)(self + 0x2DE + k * 2));
        }
        if (H(self + 0x2DC) != 0x2900)
            return;
    } else {
        for (uint16_t k = 0; k != 5; k++) {
            scroll(it, (uint32_t)(self + 0x1DD + k), (uint32_t)(self + 0x2DE + k * 2));
            H(self + 0x2DE + k * 2) = 0;
        }
    }
    scroll(it, (uint32_t)(self + 0x1DA), (uint32_t)(self + 0x2DC));
    H(self + 0x2DC) = scroll(it, (uint32_t)(self + 0x1D9), (uint32_t)(self + 0x2DC));
}

#define HIT_FLAG(p) (W(MGR + 0x2D888) + 0x88 + (p) * 4)

extern "C" int func_8006AC60(uint8_t *self, uint8_t *obj, float *off) {
    if (B(self + 0x1C14) != 2)
        return 0;
    uint32_t pn = B(obj);
    if (W(HIT_FLAG(pn - 1)) != 0)
        return 0;
    float top = F(obj + 0xC) + F(obj + 4);
    if (!(F(obj + 0xC) - F(obj + 4) < K(0xE20)))
        return 0;
    float c = F(self + 0x1C10);
    float lo = c - K(0xE24), hi = c - K(0xE28);
    float z = F(obj + 0x10), z2 = z + off[2];
    if (z > lo && z2 > lo)
        return 0;
    if (z < hi && z2 < hi)
        return 0;
    if (!(top < K(0xE20)))
        return 1;
    uint32_t pl = MGR + (pn - 1) * 0xB400;
    W(pl + 0x8C58) = W(pl + 0x8C58) & ~0x400u;
    func_8003B8C8(MGR + B(obj) * 0xB400 - 0xA5A4, 0, 1, 1, 1);
    func_8003D410(MGR + B(obj) * 0xB400 + 0x11C);
    W(HIT_FLAG(B(obj) - 1)) = 1;
    B(self + 0xA73 + B(obj)) = func_80004C18(0, 0x77);
    int all = 1;
    for (uint8_t p = 0; p < B(MGR + 0x2D874); p++)
        if (W(MGR + p * 0xB400 + 0xB8A8) == 1 && W(HIT_FLAG(p)) == 0)
            all = 0;
    if (all == 1) {
        for (int k = 0; k < 2; k++) {
            uint8_t effect = B(self + 0x310 + k);
            if (effect != NONE) {
                func_8002B37C(W(MGR + 0x2D878), effect);
                B(self + 0x310 + k) = NONE;
            }
        }
    }
    float v[3];
    uint32_t cam = W(MGR + 0x2D878);
    float up = K(0xE2C);
    uint32_t who = MGR + (B(obj) - 1) * 0xB400;
    for (int k = 0; k < 3; k++)
        *(volatile uint32_t *)&v[k] = W(cam + 0x2F8 + k * 4);
    v[1] = up;
    v[0] = v[0] - F(who + 0xB814);
    v[2] = v[2] - F(who + 0xB81C);
    func_80003A0C(self + 0xA38 + B(obj) * 0x40, v);
    func_80037D78(MGR + B(obj) * 0xB400 - 0xA5A4, W(MGR + 0x2D878) + 0x2F8, up);
    return 0;
}
