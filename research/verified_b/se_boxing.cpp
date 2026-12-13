// Boxing special event: rope bounce (0x800697F4) and animation tick (0x80069B44).
// An object (player number +0, radius +4, position +8) moved by an offset that reaches one of the four ropes of the
// square ring (side flags +0x28 .. +0x34) is pushed back along the rope normal by its inward speed (capped), the
// player is moved there (func_8003BEC4) or, when blocked, knocked back (func_80043EE8), and the rope sound plays.
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define B(a) (*(volatile uint8_t *)(uint32_t)(a))
#define F(a) (*(volatile float *)(uint32_t)(a))
#define MGR W(0x801A5B44u)
#define K(off) F(0x800F5000u + (off))

extern "C" {
int func_8003BEC4(uint32_t player, float *pos, int a, int b, int c, float x, float y);
void func_80043EE8(uint32_t player, float *push);
void func_8007B7F4(void *buf, uint32_t bank, int sound);
void func_8007C2F0(void *buf);
void func_800AE6F4(uint32_t scene, uint32_t anim, uint32_t frame);
}

static inline float fnmadds(float a, float b, float c) {
    float r;
    __asm__("fnmadds %0, %1, %2, %3" : "=f"(r) : "f"(a), "f"(b), "f"(c));
    return r;
}

extern "C" int func_800697F4(uint8_t *self, uint8_t *obj, float *off) {
    struct {                    // mirrors sp+8 .. sp+0x44
        float p[3];
        float pad0;
        float q[3];
        float pad1;
        float n[3];
        float pad2;
        uint8_t sound[0xC];
    } f;
    for (int k = 0; k < 3; k++)
        *(volatile uint32_t *)&f.p[k] = W(obj + 8 + k * 4);
    float r = F(obj + 4);
    float y = f.p[1] + off[1];
    f.p[0] = f.p[0] + off[0];
    f.p[1] = y;
    f.p[2] = f.p[2] + off[2];
    if (y - r > K(0xCAC))
        return 0;
    for (int k = 0; k < 3; k++)
        *(volatile uint32_t *)&f.q[k] = *(volatile uint32_t *)&f.p[k];
    int hit = 0;
    float x = f.p[0];
    if (x - r > K(0xCB0) && x + r < K(0xCB4)) {
        if (f.p[2] - r < K(0xCB8)) {
            f.n[1] = K(0xCBC);
            f.n[2] = K(0xCC0);
            f.n[0] = K(0xCBC);
            hit = 1;
            W(self + 0x30) = 1;
        }
        if (f.p[2] + F(obj + 4) > K(0xCC4)) {
            f.n[1] = K(0xCBC);
            f.n[2] = K(0xCC8);
            hit = 1;
            W(self + 0x2C) = 1;
            f.n[0] = K(0xCBC);
        }
    } else {
        float z = f.p[2];
        r = F(obj + 4);
        if (z - r > K(0xCB0) && z + r < K(0xCB4)) {
            if (f.p[0] - r < K(0xCB8)) {
                f.n[2] = K(0xCBC);
                f.n[0] = K(0xCC0);
                f.n[1] = K(0xCBC);
                hit = 1;
                W(self + 0x34) = 1;
            }
            if (f.p[0] + F(obj + 4) > K(0xCC4)) {
                f.n[2] = K(0xCBC);
                f.n[0] = K(0xCC8);
                hit = 1;
                W(self + 0x28) = 1;
                f.n[1] = K(0xCBC);
            }
        }
    }
    if (hit == 0)
        return 0;
    float nz = f.n[2], nx = f.n[0];
    float speed = fnmadds(off[0], nx, off[2] * nz);
    if (speed > K(0xCCC))
        speed = K(0xCCC);
    float zero = K(0xCBC);
    if (!(speed >= zero))
        return 0;
    uint32_t player = B(obj) * 0xB400;
    speed = speed + K(0xCD0);
    float pz = nz * speed, px = nx * speed;
    float back = K(0xCAC);
    f.q[0] = f.q[0] - px * back;
    f.q[2] = f.q[2] - pz * back;
    f.n[0] = px;
    f.n[2] = pz;
    if (func_8003BEC4(MGR + player - 0xA5A4, f.q, 0, 1, 0, zero, zero) == 0) {
        float up = speed + speed;
        float kick = K(0xCD4);
        f.n[0] = f.n[0] * kick;
        f.n[1] = up;
        f.n[2] = f.n[2] * kick;
        func_80043EE8(MGR + B(obj) * 0xB400 - 0xAEE0, f.n);
    }
    func_8007B7F4(f.sound, W(MGR + 0x2D894), 5);
    func_8007C2F0(f.sound);
    return 0;
}

extern "C" void func_80069B44(uint8_t *self) {
    uint32_t rec = W(self + 0x14);
    for (uint8_t i = 0; (int)i != (int)W(self + 8); i++, rec += 0x20) {
        func_800AE6F4(W(MGR + 0x2D87C) + 0x201C, rec, W(self + 0x18 + i * 4));
        int fr = W(self + 0x18 + i * 4);
        if (fr != (int)W(rec + 4)) {
            fr++;
            W(self + 0x18 + i * 4) = fr;
            if (fr == (int)W(rec + 8))
                W(self + 0x18 + i * 4) = W(rec + 4);
            W(self + 0x28 + i * 4) = 0;
        } else if (W(self + 0x28 + i * 4) != 0) {
            W(self + 0x18 + i * 4) = fr + 1;
        }
    }
}
