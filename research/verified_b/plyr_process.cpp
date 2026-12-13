// CPlayer::Process (0x80040BD8), the per-frame player update: target list, tornado hand-off, the knock-out
// countdown (+0xB390, flashing via 0x80000), respawn when outside the arena box, timers +0xB3E8 / +0xB3E6 / +0xB3E4
// (the last one starts the winner / loser intro: give back or take away held objects, name banner, announcer), the
// banner timer +0xB3CC, the control source (CPU think 0x8004AFAC or pad 0x8003D9FC with the analogue stick turned
// into a camera-relative move), acceleration / speed limits from the character stats (+0xB2D4..+0xB2D6), steering,
// grab facing, jump boosts, the anim update, position integration, the arena bounds check and weapon trails,
// powerups, shadow, concrete boots, burning / stun flashing, the collision sphere and the round-end message.
// Built with --fma: products that the original fuses are written as one expression, everything else is split.
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define H(a) (*(volatile uint16_t *)(uint32_t)(a))
#define B(a) (*(volatile uint8_t *)(uint32_t)(a))
#define F(a) (*(volatile float *)(uint32_t)(a))
#define D(a) (*(volatile double *)(uint32_t)(a))
#define MGR W(0x801A5B44u)
#define FPS W(0x800FC960u)
#define K(a) F(0x800F0000u + (a))

struct Vec3 {
    float x, y, z;
};

extern "C" {
void func_80043FB0(uint8_t *self);
void func_80042438(uint8_t *self);
void func_80044610(uint8_t *self);
void func_80043924(uint8_t *self);
void func_8002B37C(uint32_t scenery, int obj);
uint8_t func_8002B2E8(uint32_t scenery, uint32_t pos, uint32_t dir, int a, int b);
uint32_t func_8004472C(uint8_t *self);
uint32_t func_80044794(uint8_t *self);
uint32_t func_8000FFD4(int id);
void func_8005FB44(uint32_t hud, uint32_t a, uint32_t b, int c, int d, float x, float y);
void func_8007B90C(uint8_t *snd, uint32_t audio, int id, int chr);
void func_8007B878(uint8_t *snd, uint32_t audio, int id);
void func_8007B7F4(uint8_t *snd, uint32_t audio, int id);
void func_8007C2F0(uint8_t *snd);
uint8_t func_80034100(int team);
void func_8004417C(uint8_t *self);
float func_8004AFAC(uint32_t ai, Vec3 *move, uint64_t *buttons);
int func_80006838(uint32_t pads, uint32_t mask, int pad);
uint64_t func_8003D9FC(int pad, int port);
void func_800037F8(Vec3 *v);
float func_800065FC(uint32_t pads, int axis, int pad);
int func_800065AC(uint32_t pads, int button, int pad);
float func_800810E4(float x);   // sqrtf
void func_80034110(Vec3 *out, int port);
void func_80082874(void *dst, int c, uint32_t n);   // memset
float func_800037C0(Vec3 *v);
uint64_t func_8003DCE4(uint64_t buttons, int port, float stick);
uint64_t func_8003823C(uint32_t anim, uint32_t unused, uint64_t buttons);
uint64_t func_800471F8(uint32_t fx, uint32_t unused, uint64_t buttons);
float func_80004294(Vec3 *v);
void func_80004398(uint32_t rot, float angle);
void func_80003A0C(uint32_t mtx, uint32_t rot);
void func_8004629C(uint32_t obj, Vec3 *move, uint32_t mtx);
int func_80039848(uint32_t anim, float f, uint32_t unused, uint64_t buttons, Vec3 *move, uint32_t mtx);
void func_8003C2F4(uint32_t anim);
void func_80044B7C(uint32_t combat, int a);
void func_800465B8(uint32_t obj);
void func_80037E1C(uint32_t anim);
void func_80045180(uint32_t combat, uint32_t mtx);
void func_800467AC(uint32_t obj);
void func_80003918(Vec3 *out, uint32_t mtx, Vec3 *in);
void func_80079B08(Vec3 *pos, uint32_t trail);
void func_800425A4(uint8_t *self);
void func_8003D50C(uint32_t shadow);
void func_80043DE8(uint8_t *self);
void func_80047590(uint32_t fx, int a, float f);
void func_80003604(uint32_t q, int ev, int a, int b);

static inline float u2f(uint32_t v) {
    union {
        uint64_t u;
        double d;
    } c;
    c.u = 0x4330000000000000ull | v;
    return (float)(c.d - D(0x800F45D8u));
}

void func_80040BD8(uint8_t *self) {
    uint32_t p = (uint32_t)self;
    func_80043FB0(self);
    uint32_t w = W(p + 0xB3E0);
    if (w & 0x2000) {
        func_80042438(self);
        return;
    }
    if (W(p + 0xB38C) == 0) {
        uint32_t m3 = MGR + 0x30000;
        if (W(m3 - 0x2730) == 0 && (int16_t)H(p + 0xB390) > 0) {
            if ((uint8_t)(B(p + 0x8740) - 0x45) <= 1) {
                uint16_t h = H(p + 0xB390) - 1;
                H(p + 0xB390) = h;
                if ((int16_t)h <= 0) {
                    func_80044610(self);
                    return;
                }
                if (W(m3 - 0x2730) == 1)
                    W(p + 0xB3E0) = w & ~0x80000u;
                uint32_t fps = FPS;
                if ((int16_t)H(p + 0xB390) < (int16_t)((fps * 5) >> 1)) {
                    float t = F(p + 0xB3D0) - K(0x45E0) / u2f(fps);
                    F(p + 0xB3D0) = t;
                    if (t <= K(0x45E4)) {
                        uint32_t x = W(p + 0xB3E0);
                        float k = K(0x45E8);
                        W(p + 0xB3E0) = x ^ 0x80000;
                        F(p + 0xB3D0) = k;
                    }
                }
            } else {
                W(p + 0xB3E0) = w & ~0x80000u;
            }
        }
    }
    uint32_t pads = W(MGR + 0x4FC);
    uint32_t scenery = W(MGR + 0x2D878);
    float zero = K(0x45E4);
    uint64_t buttons = 0;
    Vec3 move;
    move.z = zero;
    move.x = zero;
    move.y = zero;
    uint8_t lock = B(p + 0xB3C0);
    if (lock != 0)
        B(p + 0xB3C0) = lock - 1;
    uint32_t cut = W(MGR + 0x2D8D0);
    {
        float x = F(p + 0xB300), lo = K(0x45EC), hi = K(0x45F0);
        if (x < lo || x > hi || F(p + 0xB308) < lo || F(p + 0xB308) > hi || F(p + 0xB304) < K(0x45F4) ||
            F(p + 0xB304) > K(0x45F8)) {
            uint32_t k = B(0x8017F364u);
            uint32_t sp = MGR + 0x4BC;
            W(p + 0xB2F4) = W(W(sp + k * 4));
            W(p + 0xB2FC) = W(W(sp + k * 4) + 8);
            W(p + 0xB2F8) = W(W(sp + k * 4) + 4);
            uint32_t r = W(sp + k * 4) + 0xC;
            W(p + 0xB2E8) = W(r);
            W(p + 0xB2F0) = W(r + 8);
            W(p + 0xB2EC) = W(r + 4);
            func_80043924(self);
        }
    }
    if ((int16_t)H(p + 0xB3E8) > 0)
        H(p + 0xB3E8) = H(p + 0xB3E8) - 1;
    if ((int16_t)H(p + 0xB3E6) > 0) {
        uint16_t h = H(p + 0xB3E6) - 1;
        H(p + 0xB3E6) = h;
        if ((int16_t)h == 0)
            W(p + 0x8730) |= 8;
    }
    uint8_t snd[8];
    if ((int16_t)H(p + 0xB3E4) > 0) {
        uint16_t h = H(p + 0xB3E4) - 1;
        H(p + 0xB3E4) = h;
        if ((int16_t)h == 0) {
            uint32_t f = W(p + 0xB3E0);
            if (f & 0x100) {
                W(p + 0x8730) |= 0x40;
                if (B(p + 0xB381) == 0 || B(W(MGR + 0x518) + 0x5BF) == 2) {
                    for (uint8_t i = 0; i < B(MGR + 0x2D874); i++) {
                        uint32_t m = MGR;
                        uint32_t o = m + i * 0xB400u + 0x520;
                        if (W(o + 0xB3E0) & 0x200) {
                            uint8_t held = B(o + 0xB3F1);
                            if (held != 0xC7) {
                                func_8002B37C(W(m + 0x2D878), held);
                                B(o + 0xB3F1) = 0xC7;
                            }
                        } else if (B(o + 0xB3F1) == 0xC7 && W(o + 0xB388) != 0) {
                            B(o + 0xB3F1) = func_8002B2E8(W(m + 0x2D878), o + 0xB330, o + 0xB33C, 1, 1);
                        }
                    }
                }
                uint32_t m = MGR;
                uint32_t name;
                if (B(W(m + 0x518) + 0x5BE) == 0 || B(m + 0x2D874) == B(m + 0x2D875))
                    name = func_8004472C(self);
                else
                    name = func_80044794(self);
                if (B(W(MGR + 0x518) + 0x5BF) == 2 && B(p + 0xB380) == 1)
                    name = func_8000FFD4(0x13);
                if (B(p + 0xB381) == 0 || B(W(MGR + 0x518) + 0x5BF) == 2) {
                    m = MGR;
                    if (W(W(m + 0x518) + 0x5D0) != 0 && B(m + 0x2C0 + B(p + 0xB380)) == B(m + 0x2CA)) {
                        uint32_t hud = W(m + 0x2D88C);
                        func_8005FB44(hud, name, func_8000FFD4(0xE2), 1, 1, K(0x45FC), K(0x4600));
                    } else {
                        uint32_t hud = W(MGR + 0x2D88C);
                        func_8005FB44(hud, name, func_8000FFD4(0x46), 1, 1, K(0x45FC), K(0x4600));
                    }
                }
                if (B(p + 0xB381) == 0 || B(W(MGR + 0x518) + 0x5BF) == 2) {
                    m = MGR;
                    if ((B(m + 0x2D874) == 2 || B(W(m + 0x518) + 0x5BF) == 2) && B(m + 0xB8A3) != B(m + 0x16CA3)) {
                        func_8007B90C(snd, W(m + 0x2D894), 4, B(p + 0xB383));
                        func_8007C2F0(snd);
                    } else {
                        func_8007B878(snd, W(MGR + 0x2D894), 0xF);
                        func_8007C2F0(snd);
                    }
                }
                m = MGR;
                if (B(W(m + 0x518) + 0x5BD) == 0xA) {
                    func_8007B7F4(snd, W(m + 0x2D894), 4);
                    func_8007C2F0(snd);
                }
                uint32_t fps = FPS;
                F(p + 0xB3CC) = u2f(fps * 2 + fps);
            } else if (f & 0x600) {
                if (W(W(MGR + 0x518) + 0x5CC) == 0) {
                    uint32_t fps = FPS;
                    W(p + 0x8730) |= 0x80;
                    F(p + 0xB3CC) = u2f(fps * 2 + fps);
                } else {
                    W(p + 0x8730) |= 0x80;
                    if (W(p + 0xB3F8) != 0) {
                        F(p + 0xB3CC) = K(0x45E4);
                    } else {
                        uint32_t fps = FPS;
                        F(p + 0xB3CC) = u2f(fps * 2 + fps);
                    }
                }
            }
        }
    }
    {
        float t = F(p + 0xB3CC), z = K(0x45E4);
        if (t > z) {
            float t2 = t - K(0x45E0);
            F(p + 0xB3CC) = t2;
            if (t2 == z)
                W(W(MGR + 0x2D88C) + 0x9C4) = 1;
        }
    }
    B(p + 0xB3EE) = func_80034100(B(p + 0xB380));
    float stick;
    if (B(p + 0xB3EC) == 1) {
        uint32_t m3 = MGR + 0x30000;
        if (W(m3 - 0x2764) == 0 && W(m3 - 0x272C) == 0 && W(m3 - 0x2730) == 0 &&
            W(m3 - 0x2AB8 + B(p + 0xB380) * 0x38) == 0) {
            if (W(p + 0xB3A4) == 0)
                func_8004417C(self);
            stick = func_8004AFAC(p + 0x62C, &move, &buttons);
            uint32_t m = MGR;
            if (W(W(m + 0x518) + 0x5CC) != 0) {
                uint32_t q = W(m + 0x2D540 + B(p + 0xB380) * 0x38);
                if (B(q + 0xB3EC) == 0 && func_80006838(W(m + 0x4FC), H(0x800EECC0u), B(q + 0xB384)) != 0)
                    buttons |= 0x20000;
            }
        } else {
            stick = K(0x45E4);
            uint32_t m4 = MGR + 0x30000;
            if (W(m4 - 0x2764) != 0 && (H(p + 0x873C) & 0x200) && W(m4 - 0x2AB8 + B(p + 0xB380) * 0x38) == 0)
                buttons |= 0x2000;
        }
        if (B(p + 0x87AD) == 2 || B(p + 0xB3EE) == 3) {
            float k = K(0x4604);
            move.x = move.x * k;
            move.z = move.z * k;
            stick = stick * k;
        }
        if ((W(p + 0xB3E0) & 0x800) || cut != 0) {
            stick = K(0x45E4);
            move.x = stick;
            move.z = stick;
        }
        if ((W(p + 0xB3E0) & 0x40000) && B(p + 0x8740) != 0x48) {
            float z = K(0x45E4);
            stick = z;
            move.x = z;
            move.z = z;
        }
    } else {
        uint64_t raw = func_8003D9FC(B(p + 0xB384), B(p + 0xB382));
        buttons = raw;
        if (W(MGR + 0x2D89C) != 0)
            buttons = (uint32_t)raw & 0x2000;
        Vec3 cam;
        cam.x = F(scenery + 0x2EC) - F(scenery + 0x2F8);
        cam.y = K(0x45E4);
        cam.z = F(scenery + 0x2F4) - F(scenery + 0x300);
        func_800037F8(&cam);
        float sx = -func_800065FC(pads, 0x16, B(p + 0xB384));
        float sy = -func_800065FC(pads, 0x17, B(p + 0xB384));
        if (func_800065AC(pads, 0x1A, B(p + 0xB384)) != 0)
            sx = K(0x45E0);
        else if (func_800065AC(pads, 0x1B, B(p + 0xB384)) != 0)
            sx = K(0x4608);
        if (func_800065AC(pads, 0x1C, B(p + 0xB384)) != 0)
            sy = K(0x4608);
        else if (func_800065AC(pads, 0x1D, B(p + 0xB384)) != 0)
            sy = K(0x45E0);
        float sq = sx * sx + sy * sy;
        float nx, ny;
        float z = K(0x45E4);
        if (sq > z) {
            float len = func_800810E4(sq);
            ny = sy / len;
            nx = sx / len;
        } else {
            ny = z;
            nx = z;
        }
        float ax = __builtin_fabsf(sx), ay = __builtin_fabsf(sy);
        if (ax < ay)
            ax = ay;
        stick = ax * K(0x460C);
        if (stick > K(0x45E0))
            stick = K(0x45E0);
        if (B(p + 0x87AD) == 2 || B(p + 0xB3EE) == 3 ||
            (B(W(MGR + 0x518) + 0x5BD) == 6 && (W(p + 0xAFF8) & 0x400)))
            stick = stick * K(0x4604);
        if ((W(p + 0xB3E0) & 0x800) || cut != 0)
            stick = K(0x45E4);
        if ((W(p + 0xB3E0) & 0x40000) && B(p + 0x8740) != 0x48)
            stick = K(0x45E4);
        if (W(MGR + 0x2D89C) != 0)
            stick = K(0x45E4);
        float a = ny * stick;
        float az = a * cam.z;
        float b = -nx;
        b = b * stick;
        float c = nx * stick;
        float ax2 = a * cam.x;
        move.y = K(0x45E4);
        move.z = b * cam.x - az;
        move.x = c * cam.z - ax2;
        if (W(p + 0xB3A4) == 0)
            func_8004417C(self);
    }
    uint16_t mv = H(0x8017D03Cu + B(p + 0x8740) * 0xE);
    if (mv & 1) {
        float z = K(0x45E4);
        move.z = z;
        move.x = z;
    } else if (mv & 0x200) {
        float k = K(0x4610);
        move.x = move.x * k;
        move.z = move.z * k;
    }
    if (W(p + 0xB3E0) & 0x80) {
        float z = K(0x45E4);
        buttons = 0;
        move.z = z;
        move.x = z;
    }
    float accel = u2f(B(p + 0xB2D5)) / K(0x461C) - K(0x4620) + K(0x45E0);
    float keep = K(0x4614), push = K(0x4618);
    switch (B(p + 0xB3EE)) {
    case 2:
        keep = K(0x4624);
        push = K(0x4628);
        break;
    case 3:
        keep = K(0x4604);
        push = K(0x4610);
        break;
    case 0:
    case 1:
    case 4:
        keep = K(0x4614);
        push = K(0x4618);
        break;
    }
    if (B(p + 0x8740) == 0x17)
        keep = K(0x462C);
    keep = keep * accel;
    push = push * accel;
    if (keep < K(0x4610))
        keep = K(0x4610);
    else if (keep > K(0x4630))
        keep = K(0x4630);
    if (push < K(0x4628))
        push = K(0x4628);
    else if (push > K(0x4634))
        push = K(0x4634);
    {
        float vx = F(p + 0xB318) * keep;
        float vz = F(p + 0xB320) * keep;
        float vy = F(p + 0xB31C) * K(0x4600);
        F(p + 0xB318) = move.x * push + vx;
        F(p + 0xB31C) = vy;
        F(p + 0xB320) = move.z * push + vz;
    }
    Vec3 grav;
    func_80034110(&grav, B(p + 0xB382));
    {
        float x = F(p + 0xB318) + grav.x;
        float y = F(p + 0xB31C) + grav.y;
        float z = F(p + 0xB320) + grav.z;
        float z2 = K(0x45E4);
        z = z + F(p + 0xB32C);
        x = x + F(p + 0xB324);
        F(p + 0xB324) = z2;
        y = y + F(p + 0xB328);
        F(p + 0xB328) = z2;
        F(p + 0xB32C) = z2;
        F(p + 0xB318) = x;
        F(p + 0xB31C) = y;
        F(p + 0xB320) = z;
    }
    Vec3 flat, flat2;
    func_80082874(&flat, 0, 0xC);
    flat.x = F(p + 0xB318);
    flat.z = F(p + 0xB320);
    flat2 = flat;
    float speed = func_800037C0(&flat2);
    float lim = u2f(B(p + 0xB2D4)) / K(0x4638) - K(0x463C) + K(0x45E0);
    if (speed > lim) {
        float s = lim / speed;
        F(p + 0xB318) = F(p + 0xB318) * s;
        F(p + 0xB320) = F(p + 0xB320) * s;
    }
    Vec3 turn;
    float tr = u2f(B(p + 0xB2D6)) / K(0x4640);
    turn.y = K(0x45E4);
    turn.z = move.z * tr;
    turn.x = move.x * tr;
    if (cut != 0)
        buttons = 0;
    buttons = func_8003DCE4(buttons, B(p + 0xB382), stick);
    buttons = func_8003823C(p + 0x93C, (uint32_t)buttons, buttons);   // r4 holds the low word, as in the original
    if (!(W(p + 0xB3E0) & 0x80))
        buttons = func_800471F8(p + 0x87BC, (uint32_t)buttons, buttons);
    if (((uint32_t)buttons >> 26) & 1) {
        float k = K(0x4644);
        F(p + 0xB2E8) = turn.x * k + F(p + 0xB2E8);
        F(p + 0xB2F0) = turn.z * k + F(p + 0xB2F0);
        func_800037F8((Vec3 *)(p + 0xB2E8));
        F(p + 0xB318) = F(p + 0xB2E8);
        F(p + 0xB320) = F(p + 0xB2F0);
    } else if (!(W(p + 0xB3E0) & 0x802)) {
        F(p + 0xB2E8) = F(p + 0xB2E8) + turn.x;
        F(p + 0xB2F0) = F(p + 0xB2F0) + turn.z;
        func_800037F8((Vec3 *)(p + 0xB2E8));
    }
    if (W(p + 0xB3E0) & 4) {
        uint32_t o = W(p + 0xB3A0);
        F(p + 0xB2E8) = F(o + 0xB2E8);
        F(p + 0xB2F0) = F(o + 0xB2F0);
        Vec3 dir;
        uint32_t *dw = (uint32_t *)&dir;
        dw[0] = W(p + 0xB2E8);
        dw[2] = W(p + 0xB2F0);
        dw[1] = W(p + 0xB2EC);
        func_800037F8(&dir);
        float ang = func_80004294(&dir) - K(0x4648);
        if (ang < K(0x45E4))
            ang = ang + K(0x464C);
        func_80004398(p + 0xB2E8, ang);
    }
    func_80003A0C(W(p + 0x80), p + 0xB2E8);
    if (B(p + 0xB383) == 9 && B(p + 0x8740) != 0x28 && W(p + 0x87D8) != 0 && F(p + 0xB304) < K(0x4650))
        F(p + 0xB31C) = F(p + 0xB31C) + K(0x4634);
    {
        uint8_t a = B(p + 0x8740);
        float inc;
        uint8_t c;
        if (a == 0xC) {
            if (B(p + 0x87AD) == 2) {
                c = B(p + 0xB3F0) + 1;
                B(p + 0xB3F0) = c;
                if (c > 4)
                    goto jumped;
                inc = K(0x4634);
            } else {
                c = B(p + 0xB3F0) + 1;
                B(p + 0xB3F0) = c;
                if (c > 9)
                    goto jumped;
                inc = K(0x4658);
            }
        } else if (a == 0xD) {
            c = B(p + 0xB3F0) + 1;
            B(p + 0xB3F0) = c;
            if (c > 9)
                goto jumped;
            inc = K(0x465C);
        } else if (a == 0x48) {
            c = B(p + 0xB3F0) + 1;
            B(p + 0xB3F0) = c;
            if (c > 9)
                goto jumped;
            inc = K(0x4660);
        } else {
            goto jumped;
        }
        {
            float cap = K(0x4654);
            float v = F(p + 0xB31C) + inc;
            F(p + 0xB31C) = v;
            if (v > cap)
                F(p + 0xB31C) = cap;
        }
    }
jumped:
    if (F(p + 0xB31C) > K(0x4618) || F(p + 0xB3C8) > K(0x45E4)) {
        uint32_t fps = FPS;
        float k = K(0x45E0);
        float t = F(p + 0xB3C8);
        float d = k / u2f(fps);
        W(p + 0xB3E0) |= 0x10;
        F(p + 0xB3C8) = t - d;
    } else {
        W(p + 0xB3E0) &= ~0x10u;
    }
    Vec3 step;
    {
        float k = K(0x4664);
        Vec3 s;
        s.x = F(p + 0xB318) * k;
        s.y = F(p + 0xB31C);
        s.z = F(p + 0xB320) * k;
        step = s;
    }
    int landed;
    if (W(p + 0xB3E0) & 0x40) {
        func_8004629C(p + 0x882C, &step, W(p + 0x80));
        landed = 0;
    } else {
        landed = func_80039848(p + 0x93C, stick, 0, buttons, &step, W(p + 0x80));
    }
    func_8003C2F4(p + 0x93C);
    if (landed != 0)
        W(p + 0xB3E0) &= ~2u;
    else
        W(p + 0xB3E0) |= 2;
    {
        float a = K(0x4668), b = K(0x466C);
        float fx = F(p + 0xB2DC) * a;
        float fy = F(p + 0xB2E0) * b;
        float fz = F(p + 0xB2E4) * a;
        float x = F(p + 0xB2F4) + step.x;
        float y = F(p + 0xB2F8) + step.y;
        float z = F(p + 0xB2FC) + step.z;
        F(p + 0xB2DC) = fx;
        F(p + 0xB2E0) = fy;
        F(p + 0xB2E4) = fz;
        F(p + 0xB2F4) = x;
        F(p + 0xB2F8) = y;
        F(p + 0xB2FC) = z;
    }
    if (B(W(MGR + 0x518) + 0x5BD) == 6 && (W(p + 0xAFF8) & 0x400))
        func_80044B7C(p + 0x8770, 0);
    {
        uint32_t f = W(p + 0xB3E0);
        if (f & 4) {
            uint8_t c = B(p + 0xB3ED);
            if (c != 0) {
                c = c - 1;
                B(p + 0xB3ED) = c;
                if (c == 0)
                    W(p + 0xB3E0) = f | 8;
            }
            if (W(p + 0xB3E0) & 8) {
                uint32_t o = W(p + 0xB3A0);
                F(p + 0xB2F4) = F(o + 0x8778);
                F(p + 0xB2F8) = F(o + 0x877C);
                F(p + 0xB2FC) = F(o + 0x8780);
            }
        }
    }
    F(W(p + 0x80) + 0x30) = F(p + 0xB2F4);
    F(W(p + 0x80) + 0x34) = F(p + 0xB2F8);
    F(W(p + 0x80) + 0x38) = F(p + 0xB2FC);
    if (W(p + 0xB3E0) & 0x40) {
        func_800465B8(p + 0x882C);
    } else {
        func_80037E1C(p + 0x93C);
        func_80045180(p + 0x8770, W(p + 0x80));
    }
    func_800467AC(p + 0x87F0);
    Vec3 pos, out;
    pos.y = F(p + 0xB304);
    pos.z = F(p + 0xB308);
    pos.x = F(p + 0xB300);
    func_80003918(&out, MGR + 0x270, &pos);
    if (out.x < K(0x4670) || out.x > K(0x4674) || out.y < K(0x4678) || out.y > K(0x467C)) {
        W(p + 0xB3E0) |= 1;
    } else {
        W(p + 0xB3E0) &= ~1u;
        func_80079B08((Vec3 *)(p + 0x8708), p + 0x84);
        float r = F(p + 0xAFD0);
        Vec3 t;
        t.x = F(p + 0x8708) + r;
        t.y = F(p + 0x870C);
        t.z = F(p + 0x8710);
        func_80079B08(&t, p + 0x154);
        t.x = F(p + 0x8708);
        t.y = F(p + 0x870C);
        t.z = F(p + 0x8710) + r;
        func_80079B08(&t, p + 0x224);
        t.x = F(p + 0x8708) - r;
        t.y = F(p + 0x870C);
        t.z = F(p + 0x8710);
        func_80079B08(&t, p + 0x2F4);
        t.x = F(p + 0x8708);
        t.y = F(p + 0x870C);
        t.z = F(p + 0x8710) - r;
        func_80079B08(&t, p + 0x3C4);
    }
    func_800425A4(self);
    {
        uint8_t a = B(p + 0x8740);
        if ((uint8_t)(a - 0xB) <= 2 || a == 0x48 || (a == 0xE && F(p + 0xB304) >= F(p + 0xB340))) {
            float x = F(p + 0xB330), z = F(p + 0xB338);
            F(p + 0xB33C) = x;
            F(p + 0xB344) = z;
        } else {
            float x = F(p + 0xB330), y = F(p + 0xB334), z = F(p + 0xB338);
            F(p + 0xB33C) = x;
            F(p + 0xB340) = y;
            F(p + 0xB344) = z;
        }
    }
    func_8003D50C(p + 0xAFFC);
    func_80043DE8(self);
    if (W(p + 0xB3E0) & 0x4000) {
        float f = K(0x4680) / u2f(FPS);
        if (B(W(MGR + 0x518) + 0x5BD) == 4)
            f = f * K(0x4604);
        func_80047590(p + 0x87BC, 1, f);
    }
    if (W(MGR + 0x2D8D0) == 1)
        goto unburn;
    if (W(p + 0xB38C) == 0)
        goto collide;
    {
        uint32_t f = W(p + 0xB3E0);
        if (!(f & 0x100000))
            goto unburn;
        float z = K(0x45E4);
        if (!(F(p + 0x8724) > z))
            goto unburn;
        float t = F(p + 0xB3D0) - K(0x45E0) / u2f(FPS);
        F(p + 0xB3D0) = t;
        if (t <= z) {
            float k = K(0x45E8);
            W(p + 0xB3E0) = f ^ 0x80000;
            F(p + 0xB3D0) = k;
        }
        goto collide;
    }
unburn:
    W(p + 0xB3E0) &= ~0x180000u;
collide:
    {
        float x = F(p + 0xB2F4) + F(p + 0xAFE0);
        float y = F(p + 0xB2F8) + F(p + 0xAFE4);
        float z = F(p + 0xB2FC) + F(p + 0xAFE8);
        uint32_t f = W(p + 0xB3E0);
        F(p + 0xAFD4) = x;
        F(p + 0xAFDC) = z;
        F(p + 0xAFD8) = y;
        if (!(f & 4) || (f & 0x800))
            F(p + 0xAFD8) = y + F(p + 0xAFD0);
    }
    if ((int16_t)H(p + 0xB3EA) > 0) {
        uint16_t h = H(p + 0xB3EA) - 1;
        H(p + 0xB3EA) = h;
        if ((int16_t)h == 0) {
            uint32_t m = MGR;
            for (uint8_t i = 0; i < B(m + 0x2D874); i++)
                W(m + i * 0xB400u + 0xB900) &= ~0x8000u;
            uint8_t lead = B(p + 0xB3F3);
            if (lead == 0x42)
                func_80003604(W(MGR + 0x2D884), 0x400, 1, 0);
            else
                func_80003604(W(MGR + 0x2D884), 0x400, 0, lead);
        }
    }
    W(p + 0xB3E0) &= ~0x400000u;
    for (uint8_t i = 0; i <= 3; i++)
        W(p + 0xB3AC + i * 4) = 0;
    W(p + 0xB3E0) &= ~0x200000u;
}
}
