// CPlayer target selection (0x8004417C): drops a vanished grab target, follows the combo partner while comboing,
// otherwise scores every candidate in the sorted target list (+0xB394.., count +0xB392) by facing, distance and
// height difference -- a narrow forward cone while attacking, a wider weighted score otherwise (team mates are
// scaled down) -- and stores the best one in +0xB3A0. Built with --fma: each dot product fuses its first term like the
// original fmadds, and plain multiply-then-subtract steps are kept as separate statements so they stay unfused.
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define B(a) (*(volatile uint8_t *)(uint32_t)(a))
#define F(a) (*(volatile float *)(uint32_t)(a))

struct Vec3 {
    float x, y, z;
};

extern "C" {
void func_80035480(uint32_t anim, int id);
uint32_t func_8004DB48(uint32_t combo);
int func_8004577C(uint32_t combat);
int func_800457D0(uint32_t combat, uint8_t *who);
float func_800037C0(Vec3 *v);   // vector length

void func_8004417C(uint8_t *self) {
    uint32_t p = (uint32_t)self;
    if (B(p + 0x8740) == 0x31) {
        uint32_t t = W(p + 0xB3A0);
        if ((W(t + 0xB3E0) & 4) && W(p + 0x87B8) != t)
            func_80035480(p + 0x93C, 9);
    }
    if (W(p + 0xB3E0) & 4)
        return;
    uint8_t combo = B(p + 0xB3EC);
    if (combo != 0) {
        W(p + 0xB3A0) = func_8004DB48(p + 0x62C);
        return;
    }
    W(p + 0xB3A0) = combo;
    float best = F(0x800F47A4u);
    uint32_t pick = 0xFF;
    int seen = 0;
    for (uint8_t i = 0; i < B(p + 0xB392); i++) {
        uint32_t o = W(p + 0xB394 + i * 4);
        int same = B(o + 0xB380) == B(p + 0xB380);
        int charging = func_8004577C(p + 0x8770);
        int attacking = func_800457D0(p + 0x8770, 0);
        if (same && (charging != 0 || attacking != 0))
            continue;
        if (attacking != 0) {
            float zero = F(0x800F47A8u);
            Vec3 v;
            float px = F(p + 0xB300);
            v.y = zero;
            float dx = F(o + 0xB300) - px;
            float pz = F(p + 0xB308);
            v.x = dx;
            float dz = F(o + 0xB308) - pz;
            float fz = F(p + 0xB2F0), fx = F(p + 0xB2E8);
            v.z = dz;
            if (fx * dx + fz * dz < zero)
                continue;
            float ox = fx * zero;       // separate statements: the original does not fuse these
            float oz = fz * zero;
            float bx = px - ox;
            float bz = pz - oz;
            v.x = F(o + 0xB300) - bx;
            v.z = F(o + 0xB308) - bz;
            float len = func_800037C0(&v);
            if (len == zero)
                continue;
            float vz = v.z, vx = v.x;
            float nz = vz / len;
            float nx = vx / len;
            float d2 = F(p + 0xB2E8) * nx + F(p + 0xB2F0) * nz;
            if (d2 < F(0x800F47ACu))
                continue;
            uint32_t m = W(p + 0x80);
            float side = F(m) * vx + F(m + 8) * vz;
            if (side < zero)
                side = -side;
            if (side > F(0x800F47B0u))
                continue;
            float near = F(0x800F47B4u) / len;
            Vec3 u;
            u.x = v.x;
            u.z = v.z;
            u.y = F(o + 0xB304) - F(p + 0xB304);
            float one = F(0x800F47B8u);
            float score = (d2 + one) + near;
            float l2 = func_800037C0(&u);
            float h = u.y / l2;
            if (h < F(0x800F47A8u))
                h = -h;
            float hk = h * F(0x800F47BCu);
            float hs = one - hk;
            score = score * hs;
            if (score > best) {
                best = score;
                pick = i;
            }
            continue;
        }
        Vec3 v, q;
        v.x = F(o + 0xB300) - F(p + 0xB300);
        v.y = F(o + 0xB304) - F(p + 0xB304);
        v.z = F(o + 0xB308) - F(p + 0xB308);
        float zero = F(0x800F47A8u);
        q = v;
        q.y = zero;
        float len = func_800037C0(&v);
        if (len == zero)
            continue;
        float rise = v.y / len;
        float l2 = func_800037C0(&q);
        if (l2 > zero) {
            q.x = q.x / l2;
            q.z = q.z / l2;
        }
        float face = F(p + 0xB2E8) * q.x + F(p + 0xB2F0) * q.z;
        if (charging != 0 && seen != 0 && face < zero)
            continue;
        float k = charging != 0 ? F(0x800F47B4u) : F(0x800F47C0u);
        if (len != F(0x800F47A8u))
            ;
        else
            len = F(0x800F47C4u);
        float near = k / len;
        float one = F(0x800F47B8u);
        float score = (face + one) + near;
        float hk;
        if (rise < F(0x800F47A8u))
            hk = -rise * F(0x800F47BCu);
        else
            hk = rise * F(0x800F47BCu);
        float hs = one - hk;
        score = score * hs;
        if (same)
            score = score * F(0x800F47C8u);
        if (score > best || (charging != 0 && face > F(0x800F47A8u) && seen == 0)) {
            best = score;
            pick = i;
        }
        if (face > F(0x800F47A8u))
            seen = 1;
    }
    if (pick != 0xFF)
        W(p + 0xB3A0) = W(p + 0xB394 + pick * 4);
}
}
