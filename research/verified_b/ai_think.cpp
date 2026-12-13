// CPU opponent decision step (0x8004AFAC). For the AI state s (own player +0x64, target link +0x68, personality
// bytes +0x2E0..+0x2F2) it picks the target (the linked player or the one that grabbed us), updates its cooldowns,
// finds the arena zone it stands in, measures the distances to the target, chooses where to walk (the target, a
// scenery object to pick up (0x8004AB18), a zone exit or the arena centre while carrying a hazard), and decides the
// action bits for this frame: attacks when in range with personality-weighted dice, blocks, throws or drops what it
// carries, dodges hazards, taunts, climbs, uses power-ups, picks up objects (0x8004A7C0) and walks waypoint routes.
// The action mask (64 bits) is written through the third argument, the walking vector through the second, and the
// walking speed is returned.
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define H(a) (*(volatile int16_t *)(uint32_t)(a))
#define UH(a) (*(volatile uint16_t *)(uint32_t)(a))
#define B(a) (*(volatile uint8_t *)(uint32_t)(a))
#define SB(a) (*(volatile int8_t *)(uint32_t)(a))
#define F(a) (*(volatile float *)(uint32_t)(a))
#define MGR W(0x801A5B44u)
#define K(off) F(0x800F0000u + (off))
#define FPS W(0x800FC960u)
#define FPS_LO UH(0x800FC962u)
#define ENV W(MGR + 0x2D87C)
#define ZONES W(MGR + 0x4B8)
#define ME W(s + 0x64)
#define ARENA B(W(MGR + 0x518) + 0x5BD)
#define MOVES 0x8017D03Cu
#define OBJ(i) (ENV + (i) * 0x1BB0 + 0x22AC)
#define OBJTYPE(i) W(ENV + 0x3E40 + (i) * 0x1BB0)
#define HI(x) ((uint64_t)(x) << 32)

extern "C" {
int func_8002F338(uint32_t env, uint32_t list);
int func_8004A714(void *self, uint32_t pos);
float func_800037C0(float *v);
void func_800037F8(float *v);
float func_80004404(uint32_t a, uint32_t b);
int func_8004AE64(void *self, float *out);
int func_800457A4(uint32_t carry);
int func_8004577C(uint32_t carry);
int func_8004AB18(void *self);
void func_8004A1B4(void *self, float *from, float *to, float *out);
int func_8004A664(void *self, uint32_t pos);
int func_800827AC(void);                                        // rand
int func_80004C18(int lo, int hi);
int func_80031260(uint32_t env, uint32_t pos, float r);
void func_8004D7F4(void *self);
int func_80031F18(uint32_t env, uint32_t obj);
int func_8003C0AC(uint32_t guard, int a);
int func_8004A524(void *self, float *pos);
int func_8004A7C0(void *self, void *out, float range);
float func_80004294(float *v);
void func_80004398(float *v, float angle);
float func_80004B70(void);

static inline void copy3(volatile float *d, uint32_t src) {
    volatile uint32_t *dw = (volatile uint32_t *)d;
    dw[0] = W(src);
    dw[1] = W(src + 4);
    dw[2] = W(src + 8);
}

static inline float per_frame(float k) {
    return k / (float)FPS;
}

static inline int rand100(void) {
    return func_800827AC() % 100;
}

static inline void waypoint(uint32_t s, uint32_t table, uint32_t idx_at, volatile float *D, float *dir) {
    uint32_t i = B(s + idx_at) * 0xC;
    D[1] = K(0x4AD0);
    D[0] = F(table + i) - F(ME + 0xB300);
    D[2] = F(table + 8 + i) - F(ME + 0xB308);
    if (func_800037C0(dir) < K(0x4B3C)) {
        uint8_t t = B(s + idx_at) + 1;
        B(s + idx_at) = t;
        if (t == 8)
            B(s + idx_at) = 0;
    }
}

float func_8004AFAC(uint8_t *self, float *out, uint32_t *actions) {
    uint32_t s = (uint32_t)self;
    uint32_t tgt = W(W(s + 0x68));
    if (tgt == 0) {
        tgt = W(ME + 0x87B8);
        if (tgt == 0) {
            float z = K(0x4AD0);
            out[2] = z;
            out[0] = z;
            out[1] = z;
            return z;
        }
    }
    uint32_t me = ME;
    W(s + 0xAC) = B(tgt + 0xB36C) == 2;
    int me_down = B(me + 0xB36C) == 2;
    uint16_t cmd = UH(me + 0x873C);
    uint8_t carry0 = B(me + 0x87AE);
    uint8_t tanim = B(tgt + 0x8740);
    uint32_t tpos = tgt + 0xB300, mpos = me + 0xB300;
    int powered = (W(me + 0xB3E0) >> 18) & 1;
    uint64_t act = 0;
    int on_object = 0, at_target = 0, can_retreat = 1, attackable = 1, hazard = 0, attack_now = 0, in_range = 0;
    int busy = 0, reached = 0;
    float zero = K(0x4AD0);
    float from[3], to[3], path[3], dir[3], tmp[3];
    volatile float *FR = from, *TO = to, *PA = path, *D = dir, *T3 = tmp;
    uint8_t scratch[8];

    if (F(s + 0x150) > zero)
        F(s + 0x150) = F(s + 0x150) - per_frame(K(0x4AE0));
    if (F(s + 0x154) > zero)
        F(s + 0x154) = F(s + 0x154) - per_frame(K(0x4AE0));
    if (W(s + 0x300) != 0)
        hazard = 0;
    else if (carry0 == 0xC7)
        hazard = 1;
    else if (carry0 != 0x63 && B(OBJTYPE(carry0) + 0x7B) == 1)
        hazard = 1;
    if (W(W(MGR + 0x518) + 0x5CC) != 0) {
        uint32_t m2 = ME;
        int v = 0;
        if (F(m2 + 0x87E0) < F(s + 0x2D8) * K(0x4AE4))
            v = (B(W(MGR + 0x2D540 + B(m2 + 0xB380) * 0x38) + 0xB3EC) & 1) != 0;
        W(s + 0x2DC) = v;
    }
    {
        uint8_t a = B(ME + 0x8740);
        W(s + 0xA8) = (uint32_t)(a - 0xC) <= 2 || a == 0x48;
    }
    B(s + 0x2C0) = 0;
    B(s + 0x2C1) = 0;
    F(s + 0x2F8) = F(s + 0x2F8) + per_frame(K(0x4AE0));
    uint8_t n = B(s + 0x2C0) + func_8002F338(ENV, s + 0x158);
    B(s + 0x2C0) = n;
    uint32_t o2 = W(MGR + 0x2D880);
    if (o2 != 0) {
        uint32_t vt = W(o2);
        int r = ((int (*)(uint32_t, uint32_t, uint32_t))W(vt + 0x54))(o2 + H(vt + 0x50), s + 0x158 + n * 0x14, s + 0x2C1);
        B(s + 0x2C0) = B(s + 0x2C0) + r;
    }
    if (B(s + 0x2C1) & 1)
        B(s + 0x2C2) = func_8004A714(self, mpos);
    else
        B(s + 0x2C2) = 0xFF;
    uint32_t tmove = tanim * 0xE;
    {
        uint32_t z = ZONES;
        int zone = -1;
        uint8_t cnt = B(z + 0x7CC);
        for (int k = 0; k < cnt; k++) {
            uint32_t b = z + k * 0x7C;
            float x = F(mpos);
            if (x > F(b) && x < F(b + 0xC)) {
                float y = F(mpos + 4);
                if (y > F(b + 4) && y < F(b + 0x10)) {
                    float w = F(mpos + 8);
                    if (w > F(b + 8) && w < F(b + 0x14)) {
                        zone = (int8_t)k;
                        break;
                    }
                }
            }
        }
        if (zone == -1 || zone != SB(s + 0x138)) {
            B(s + 0x138) = zone;
            W(s + 0x134) = 0;
        } else if ((uint32_t)(B(ME + 0x8740) - 7) <= 1) {
            W(s + 0x134) = 1;
        }
    }
    if ((UH(MOVES + tmove) & 0x40) || (UH(tgt + 0x873C) & 0x100))
        attackable = 0;
    D[0] = F(mpos) - F(tpos);
    D[1] = F(mpos + 4) - F(tpos + 4);
    D[2] = F(mpos + 8) - F(tpos + 8);
    F(s + 0x8C) = func_800037C0(dir);
    {
        uint32_t m2 = ME;
        uint32_t other = W(m2 + 0xB394);
        if (B(m2 + 0xB392) <= 1 || tgt == other || other == 0)
            F(s + 0x90) = F(s + 0x8C);
        else
            F(s + 0x90) = func_80004404(m2 + 0xB2F4, other + 0xB2F4);
    }
    D[1] = K(0x4AD0);
    F(s + 0x94) = func_800037C0(dir);
    if (cmd & 1)
        F(s + 0x10) = K(0x4AE8);
    if (cmd & 0x10)
        W(s + 0x2C) = 1;
    if (W(s + 0x2C) == 1) {
        int c = W(s + 0x30) + 1;
        W(s + 0x30) = c;
        if (c > 2) {
            int8_t v = SB(s + 0x2EC);
            W(s + 0x2C) = 0;
            W(s + 0x30) = 0;
            B(s + 0x2EC) = v <= 0x5F ? (uint8_t)(v + 5) : 0x64;
        }
    } else {
        W(s + 0x2C) = 0;
        W(s + 0x30) = 0;
    }
    float reach = F(ME + 0xAFD0) + F(tgt + 0xAFD0);
    FR[0] = F(mpos);
    FR[1] = F(mpos + 4);
    FR[2] = F(mpos + 8);
    int avoid = func_8004AE64(self, to);
    float range = (float)SB(s + 0x2E1);
    if (W(ME + 0x87D8) != 0) {
        range = K(0x4AF8);
    } else if (W(tgt + 0x87D8) != 0) {
        range = K(0x4AFC);
    } else if (func_800457A4(tgt + 0x8770) != 0 && F(tgt + 0x87C8) > K(0x4B00)) {
        range = K(0x4B04);
    } else if (F(s + 0x2F8) >= K(0x4B08)) {
        range = K(0x4AFC);
    }
    if (attackable && F(s + 0x150) > K(0x4AD0))
        range = K(0x4AD0);
    int near = 0;
    if (F(s + 0x8C) <= range) {
        near = 1;
        if (F(s + 0x34) >= (float)(FPS * 3))
            near = 0;
    }
    // where to walk
    int mode;  // 0: object, 1: zone / target, 2: path only
    uint32_t m3 = ME;
    if (B(m3 + 0x87AE) == 0x63 && !near && !me_down && avoid == 0)
        mode = 0;
    else if (attackable == 0 && avoid == 0 && B(m3 + 0x87AE) != 0xC7)
        mode = 0;
    else if (B(ME + 0x87AF) != 7)
        mode = avoid != 0 ? 3 : 1;
    else if (avoid != 0)
        mode = 3;
    else if (me_down)
        mode = 1;
    else
        mode = 0;
    int compare = 1;
    if (mode == 0) {
        int idx = func_8004AB18(self);
        W(s + 8) = idx;
        if (idx != -1 && !(cmd & 1)) {
            uint32_t o = OBJ(idx);
            TO[0] = F(o + 0x1B6C);
            TO[1] = F(o + 0x1B70);
            TO[2] = F(o + 0x1B74);
            UH(s + 0x2D0) = 0;
            func_8004A1B4(self, from, to, path);
            compare = 0;
        } else {
            if (SB(s + 0x2C2) != -1) {
                if (func_8004A664(self, tpos) != 0) {
                    at_target = 1;
                    copy3(TO, tpos);
                } else {
                    copy3(TO, ZONES + SB(s + 0x2C2) * 0x7C + 0x18);
                }
            } else {
                at_target = 1;
                copy3(TO, tpos);
            }
            UH(s + 0x2D0) = 0;
            F(s + 0x34) = K(0x4AD0);
            func_8004A1B4(self, from, to, path);
        }
    } else {
        if (mode == 1) {
            if (SB(s + 0x2C2) != -1) {
                if (func_8004A664(self, tpos) != 0) {
                    at_target = 1;
                    copy3(TO, tpos);
                } else {
                    copy3(TO, ZONES + SB(s + 0x2C2) * 0x7C + 0x18);
                }
            } else {
                at_target = 1;
                copy3(TO, tpos);
            }
        }
        UH(s + 0x2D0) = 0;
        func_8004A1B4(self, from, to, path);
    }
    if (compare && TO[0] == PA[0] && TO[1] == PA[1] && TO[2] == PA[2])
        reached = 1;
    D[0] = PA[0] - F(mpos);
    D[1] = K(0x4AD0);
    D[2] = PA[2] - F(mpos + 8);
    // reaction timer
    {
        float t = F(s + 0x44);
        if (t > K(0x4AD0)) {
            t = t - per_frame(K(0x4AE0));
            F(s + 0x44) = t;
            if (t <= K(0x4AD0))
                act |= 2;
            busy = 1;
        } else if (t != K(0x4AE8) && (tanim == 0x16 || tanim == 0x10 || tanim == 0x11 || tanim == 0x3B ||
                                      tanim == 0x32 || tanim == 0x3A)) {
            int m = rand100();
            int lim = SB(s + 0x2E4) + 0x19;
            if (m < lim || tanim == 0x16)
                F(s + 0x44) = (float)(100 - (lim * 4) / 5) / K(0x4AF8);
            else
                F(s + 0x44) = K(0x4AE8);
            busy = 1;
        }
    }
    uint8_t carry = B(ME + 0x87AE);
    if (carry == 0x63) {
        float none = K(0x4AE8), z = K(0x4AD0);
        UH(s + 0x4A) = 0xFFFF;
        F(s + 0x2D4) = z;
        F(s + 0xC) = none;
        F(s + 0x1C) = none;
        F(s + 0x20) = none;
        float extra = K(0x4B08);
        if (tanim == 0x16) {
            F(s + 0x34) = z;
            extra = K(0x4B0C);
        }
        if (F(s + 0x8C) < reach + extra && F(s + 0x34) < (float)(FPS * 3) && (tanim == 0x16 || attackable)) {
            in_range = 1;
            if (F(s + 0x10) == none)
                F(s + 0x10) = z;
            if (!busy) {
                if (F(s + 0x10) >= (float)((100 - SB(s + 0x2EC)) / 5)) {
                    int flag = W(s + 0x38);
                    F(s + 0x10) = z;
                    act |= flag ? 8 : 0x10;
                }
                F(s + 0x34) = F(s + 0x34) + K(0x4AE0);
                if ((UH(ME + 0x873C) & 0x400) && func_80004C18(0, 100) > SB(s + 0x2F2))
                    F(s + 0x34) = (float)(FPS * 3);
                float c = F(s + 0x10);
                if (c != K(0x4AE8))
                    F(s + 0x10) = c + K(0x4AE0);
            }
        } else {
            F(s + 0x44) = K(0x4AD0);
            W(s + 0x38) = rand100() < SB(s + 0x2EF) ? 0 : 1;
            if (at_target == 0)
                F(s + 0x10) = K(0x4AE8);
            if (W(s + 8) != -1) {
                on_object = func_80031260(ENV, mpos, F(ME + 0xAFD0)) == (int)W(s + 8);
                if (on_object == 1 && H(s + 0x18) == -1)
                    UH(s + 0x18) = (100 - SB(s + 0x2EE)) / 5;
                if (H(s + 0x18) == 0) {
                    act |= 1;
                    func_8004D7F4(self);
                }
            }
        }
    } else if (!busy) {
        float fps = (float)FPS;
        float hold = F(s + 0x2D4) + K(0x4AE0) / fps;
        F(s + 0x2D4) = hold;
        if (hold >= K(0x4B10)) {
            act |= 0x80000;
        } else if (carry == 0xC7) {
            int16_t h = H(s + 0x4A);
            if (h == -1) {
                UH(s + 0x4A) = FPS_LO;
                int found = 0;
                uint32_t z = ZONES, c = z + 0x7C0;
                if (F(z + 0x7C0) != K(0x4B14)) {
                    float d[3];
                    volatile float *DD = d;
                    DD[0] = F(mpos) - F(c);
                    DD[1] = K(0x4AD0);
                    DD[2] = F(mpos + 8) - F(c + 8);
                    if (func_800037C0(d) > K(0x4B18)) {
                        found = 1;
                        F(s + 0x4C) = F(z + 0x7C0);
                        F(s + 0x50) = F(c + 4);
                        F(s + 0x54) = F(c + 8);
                    }
                }
                if (!found) {
                    float half = K(0x4AF8), zz = K(0x4AD0);
                    float vx = (K(0x4B1C) - F(mpos)) * half;
                    float vz = (K(0x4B18) - F(mpos + 8)) * half;
                    F(s + 0x50) = zz;
                    F(s + 0x4C) = vx + F(mpos);
                    F(s + 0x54) = vz + F(mpos + 8);
                }
            } else if (h > 0) {
                h = h - 1;
                UH(s + 0x4A) = h;
                if (h == 0) {
                    if (ARENA == 2)
                        act |= 0x200;
                    else
                        act |= func_80004C18(0, 100) > 0x32 ? 0x200 : 0x100;
                }
            }
            reached = 0;
            D[0] = F(s + 0x4C) - F(mpos);
            D[1] = K(0x4AD0);
            D[2] = F(s + 0x54) - F(mpos + 8);
        } else if (W(s + 0x300) != 0) {
            if (B(ME + 0xB36C) != 2) {
                act |= 0x100000;
                F(s + 0x2D4) = K(0x4AD0);
                func_8004D7F4(self);
            }
        } else {
            UH(s + 0x4A) = 0xFFFF;
            uint8_t kind = B(OBJTYPE(carry) + 0x7B);
            if (W(s + 0xAC) != 0) {
                if (kind <= 1 || kind == 7) {
                    act |= 0x100000;
                    F(s + 0x2D4) = K(0x4AD0);
                    func_8004D7F4(self);
                } else if (kind <= 4) {
                    act |= 0x80000;
                    F(s + 0x2D4) = K(0x4AD0);
                    func_8004D7F4(self);
                }
            } else {
                float z = K(0x4AD0);
                UH(s + 0x18) = 0xFFFF;
                F(s + 0x34) = z;
                float c = F(s + 0x1C);
                if (c >= z)
                    F(s + 0x1C) = c - K(0x4B20) / fps;
                float lim = z;
                if (kind <= 1) {
                    lim = K(0x4B24) - (float)(H(s + 0x132) * 10);
                    if (lim < K(0x4B28))
                        lim = K(0x4B28);
                } else if (kind <= 4) {
                    lim = K(0x4B20);
                    float dy = F(tpos + 4) - F(mpos + 4);
                    if ((double)__builtin_fabsf(dy) > *(volatile double *)0x800F4B30u)
                        can_retreat = 0;
                }
                if (!attackable)
                    lim = K(0x4AD0);
                if (kind == 7)
                    lim = K(0x4B38);
                if (F(s + 0x8C) < lim && can_retreat)
                    F(s + 0x1C) = K(0x4AE8);
                if (func_80031F18(ENV, ENV + carry * 0x1BB0 + 0x22AC) != 0)
                    F(s + 0x1C) = K(0x4AE8);
                float zz = K(0x4AD0);
                if (F(s + 0x1C) < zz) {
                    if (kind <= 1 || kind == 7) {
                        int guarded = func_8003C0AC(tgt + 0x93C, 0);
                        float none = K(0x4AE8), z2 = K(0x4AD0);
                        F(s + 0x20) = none;
                        if ((F(s + 0xC) >= z2 && F(s + 0x8C) > lim) || guarded != 0) {
                            act |= 0x4000;
                            F(s + 0xC) = F(s + 0xC) - K(0x4B20) / (float)FPS;
                        } else {
                            F(s + 0x2D4) = z2;
                            act |= 0x100000;
                            func_8004D7F4(self);
                        }
                    } else if (kind <= 4) {
                        float t = F(s + 0x20);
                        F(s + 0xC) = K(0x4AE8);
                        if (t >= zz)
                            F(s + 0x20) = t - K(0x4B20) / (float)FPS;
                        if ((F(s + 0x8C) > K(0x4B20) || !can_retreat) && F(s + 0x20) >= zz) {
                            act |= 0x4000;
                        } else {
                            in_range = 1;
                            if (UH(ME + 0x873C) & 0x400)
                                UH(s + 0x5C) = func_80004C18(0, 100) > SB(s + 0x2F2) ? FPS_LO : 0;
                            int16_t h = H(s + 0x5C);
                            if (h > 0) {
                                UH(s + 0x5C) = h - 1;
                            } else {
                                func_8004D7F4(self);
                                act |= 0x20;
                                act |= 0x40;
                                act |= 0x80;
                            }
                        }
                    }
                }
            }
        }
    }
    if ((cmd & 0xA) == 0xA) {
        if (hazard)
            act |= 0x100000;
        else if (!(cmd & 4))
            act |= 4;
    }
    if (powered == 0) {
        F(s + 0x2C8) = K(0x4AD0);
    } else if (!(cmd & 4)) {
        float t = F(s + 0x2C8);
        if (t <= K(0x4AD0)) {
            act |= 4;
            F(s + 0x2C8) = K(0x4AE4);
        } else {
            F(s + 0x2C8) = t - per_frame(K(0x4AE0));
        }
    }
    {
        int r = func_8004A524(self, from);
        if (r == 0 && W(s + 0xA4) != 0)
            W(s + 0x9C) = 1;
        int pend = W(s + 0x9C);
        W(s + 0xA4) = r;
        if (pend != 0 && W(s + 0xA8) == 0) {
            if (hazard) {
                W(s + 0x9C) = 0;
                act |= 0x100000;
            } else {
                act |= 4;
                W(s + 0x9C) = hazard;
            }
        }
    }
    if ((cmd & 0x40) && on_object == 0) {
        if (hazard)
            act |= 0x100000;
        else if (B(ME + 0x87AE) == 0x63 && at_target == 1)
            act |= 0x10;
        else if (!(cmd & 4))
            act |= 1;
    }
    if (cmd & 0x20)
        act |= 4;
    if (W(s + 0x300) != 0 && W(ME + 0x87D8) != 0) {
        reached = 0;
        waypoint(s, 0x801825BCu, 0x130, D, dir);
    }
    if (ARENA == 6 && (uint32_t)(B(ME + 0x8740) - 0x38) <= 1) {
        reached = 0;
        waypoint(s, 0x8018261Cu, 0x131, D, dir);
    }
    int pick = func_8004A7C0(self, scratch, K(0x4B40));
    if (pick != 0x63) {
        act &= ~(uint64_t)1;
        if (B(s + 0x40) == 0) {
            int8_t a = rand100();
            int8_t b = rand100();
            uint8_t v;
            if (func_80031F18(ENV, ENV + pick * 0x1BB0 + 0x22AC) != 0) {
                v = 2;
            } else if (a < SB(s + 0x2F1)) {
                v = SB(s + 0x2E5) > b ? 2 : 3;
            } else if (SB(s + 0x2E6) > b) {
                B(s + 0x40) = 1;
                F(s + 0x14) = (float)FPS;
                goto picked;
            } else {
                v = 3;
            }
            B(s + 0x40) = v;
        }
    } else {
        B(s + 0x40) = 0;
    }
picked:
    if (B(s + 0x40) == 2 && B(ME + 0x87AE) == 0x63) {
        act |= 1;
        UH(s + 0x18) = 0xFFFF;
        func_8004D7F4(self);
    }
    if ((cmd & 0x80) && B(ME + 0x87AE) == 0x63) {
        float t = F(s + 0x3C);
        if (t == K(0x4AE8)) {
            if (SB(s + 0x2F0) > (int8_t)rand100() && F(ME + 0xB304) > F(tgt + 0xB304) && F(s + 0x94) < K(0x4B44)) {
                int r = func_800827AC() % 200;
                F(s + 0x3C) = ((float)r / K(0x4B48)) * ((float)FPS / K(0x4B20));
            }
        } else if (t == K(0x4AD0)) {
            float d = F(s + 0x94);
            if (d < K(0x4B04))
                act |= 0x10;
            else if (d < K(0x4B44))
                act |= 8;
        } else {
            F(s + 0x3C) = t - K(0x4AE0);
        }
    } else {
        F(s + 0x3C) = K(0x4AE8);
    }
    if (B(MOVES + tmove + 0xB) != 0 && B(s + 0x41) == 0) {
        float cap = K(0x4B20);
        if (F(s + 0x8C) < cap) {
            int8_t m = rand100();
            uint32_t lim = B(s + 0x2E2);
            if (W(tgt + 0x87D8) != 0)
                lim >>= 1;
            if ((int)lim > m) {
                act |= 0x400;
                B(s + 0x41) = 1;
                int r = func_800827AC() % 50;
                float t = (float)(r + SB(s + 0x2E3)) / K(0x4B4C);
                F(s + 0x14) = t;
                if (t < cap)
                    F(s + 0x14) = cap;
                F(s + 0x14) = F(s + 0x14) * ((float)FPS / cap);
            } else {
                B(s + 0x41) = 2;
                F(s + 0x14) = (float)(FPS + FPS);
            }
        }
    }
    {
        float t = F(s + 0x14), z = K(0x4AD0);
        if (t > z) {
            t = t - K(0x4AE0);
            F(s + 0x14) = t;
            if (t > z) {
                if (B(s + 0x41) == 1)
                    act |= 0x800;
            } else {
                if (B(s + 0x41) == 1)
                    act |= 0x1000;
                B(s + 0x41) = 0;
            }
        }
    }
    if (B(ME + 0x87AF) == 7) {
        float one = K(0x4AE0);
        float t = F(s + 0x2C4) - one / (float)FPS;
        F(s + 0x2C4) = t;
        if (t <= K(0x4AD0)) {
            int r = func_80004C18(0, 100);
            act |= 0x100000;
            F(s + 0x2C4) = (float)r / K(0x4AF8) + one;
        }
    }
    {
        uint32_t m2 = ME;
        if (F(m2 + 0x87D4) == K(0x4AF8) && W(m2 + 0x87D8) == 0 && F(s + 0x8C) > K(0x4B44)) {
            if (W(s + 0x30C) != 0) {
                if (W(s + 0x308) == 0)
                    act |= HI(0x40);
            } else {
                act |= 0x8000;
            }
        }
    }
    {
        uint32_t m2 = ME;
        if (F(m2 + 0x87D4) < K(0x4B50) && W(m2 + 0x87D8) == 0 && B(m2 + 0x87AD) == 0 && B(m2 + 0xB36C) != 2 &&
            F(s + 0x90) > K(0x4B44) && F(m2 + 0x87E0) > K(0x4B04) && func_800457A4(tgt + 0x8770) == 0 &&
            func_80004C18(0, 0x3E8) <= 3 && !(W(ME + 0x8738) & 0x10))
            act |= 0x10000;
    }
    if (W(s + 0x2DC) != 0) {
        uint32_t m2 = ME;
        if (B(m2 + 0x87AE) != 0x63 && func_8004577C(m2 + 0x8770) != 0) {
            act |= 0x100000;
        } else {
            act |= 0x20000;
            W(s + 0x2DC) = 0;
        }
    }
    if (cmd & 1) {
        int16_t h = H(s + 0x48);
        if (h == -1)
            UH(s + 0x48) = FPS_LO + (uint32_t)((100 - SB(s + 0x2E7)) * FPS) / 25;
        else if (h > 0)
            UH(s + 0x48) = h - 1;
        else
            act |= 0x40000000;
    } else {
        UH(s + 0x48) = 0xFFFF;
    }
    if (B(ME + 0x8740) == 0x2F) {
        if (H(s + 0x58) <= 0) {
            B(s + 0x5A) = 1 - B(s + 0x5A);
            int r = func_80004C18(0x32, 0x64);
            UH(s + 0x58) = (int)((float)(FPS * r) / K(0x4AF8));
        }
        float z = K(0x4AD0);
        UH(s + 0x58) = UH(s + 0x58) - 1;
        reached = 0;
        uint32_t m2 = ME;
        D[1] = z;
        D[0] = F(m2 + 0xB2E8);
        D[2] = F(m2 + 0xB2F0);
        float ang = func_80004294(dir);
        float step = K(0x4B54) / (float)FPS;
        if (B(s + 0x5A) == 0) {
            ang = ang + step;
            if (ang >= K(0x4B58))
                ang = ang - K(0x4B58);
        } else {
            ang = ang - step;
            if (ang < z)
                ang = ang + K(0x4B58);
        }
        func_80004398(dir, ang);
    }
    if (W(s + 0x300) != 0) {
        act &= ~(uint64_t)1;
        float t = F(s + 0x2CC);
        if (t < K(0x4AD0)) {
            uint32_t m2 = ME;
            if (F(s + 0x8C) < K(0x4B48) && W(m2 + 0x87D8) == 0 && B(m2 + 0xB36C) != 2 && B(m2 + 0x87AE) == 0x63) {
                act |= 0x40000;
                if (UH(m2 + 0x873C) & 0x800) {
                    float r = func_80004B70();
                    F(s + 0x2CC) = (r + K(0x4AE4)) * ((float)FPS * K(0x4B28));
                }
            }
        } else {
            F(s + 0x2CC) = t - K(0x4AE0);
        }
    }
    if (W(s + 0x30C) != 0) {
        uint32_t m2 = ME;
        uint8_t size = B(m2 + 0xB383);
        if (size == 8) {
            int16_t h = H(s + 0x2F4);
            if (h == 0) {
                W(0x8017F108u) = 1;
                UH(s + 0x2F4) = 0xFFFF;
            } else if (h > 0) {
                UH(s + 0x2F4) = h - 1;
            }
        } else if (size == 1 && B(m2 + 0x87AE) != 0x63 && func_8004577C(m2 + 0x8770) != 0 &&
                   B(OBJTYPE(B(ME + 0x87AE)) + 0x85) == 2) {
            act &= ~(uint64_t)0x100000;
            act &= ~(uint64_t)0x4000;
            act &= ~(uint64_t)0x80000;
            act |= HI(0x20);
        }
    }
    {
        int16_t h = H(s + 0x13A);
        if (h > 0)
            UH(s + 0x13A) = h - 1;
    }
    if (((act >> 20) & 1) || ((act >> 6) & 1) || ((act >> 7) & 1) || ((act >> 5) & 1))
        UH(s + 0x13A) = 0x14;
    if ((act >> 14) & 1) {
        if (H(s + 0x13A) > 0)
            act &= ~(uint64_t)0x4000;
        else
            W(s + 0x13C) = 1;
    } else {
        if (W(s + 0x13C) != 0) {
            if (func_8004577C(ME + 0x8770) != 0) {
                act |= 0x100000;
            } else if (func_800457A4(ME + 0x8770) != 0) {
                act |= 0x20;
                act |= 0x80;
                act |= 0x40;
            }
        }
        W(s + 0x13C) = 0;
    }
    {
        int b19 = (act >> 19) & 1;
        UH(ME + 0x873C) = 0;
        if (b19) {
            act &= ~(uint64_t)0x20;
            act &= ~(uint64_t)0x40;
            act &= ~(uint64_t)0x80;
        }
    }
    UH(tgt + 0x873C) = UH(tgt + 0x873C) & 0xFEFF;
    float stop = K(0x4B5C);
    float dist = func_800037C0(dir);
    if (reached != 0 && at_target != 0) {
        uint32_t m2 = ME;
        dist = dist - F(m2 + 0xAFD0);
        dist = dist - F(tgt + 0xAFD0);
        if (func_800457A4(m2 + 0x8770) != 0)
            stop = can_retreat ? K(0x4B40) : K(0x4B60);
        else
            stop = K(0x4B3C);
    }
    if (dist <= stop) {
        float z = K(0x4AD0);
        out[2] = z;
        out[0] = z;
        out[1] = z;
        if (func_800457A4(ME + 0x8770) != 0) {
            float t = F(s + 0x2FC) + K(0x4AE0) / (float)FPS;
            F(s + 0x2FC) = t;
            if (t > K(0x4B64))
                act |= 0x80000;
        }
        if (at_target != 0 && in_range == 0) {
            W(s + 0x148) = 0;
            if (W(s + 0x140) == 0) {
                W(s + 0x140) = 1;
                F(s + 0x144) = K(0x4AE0);
            } else {
                float zz = K(0x4AD0);
                float t = F(s + 0x144) - K(0x4AE0) / (float)FPS;
                F(s + 0x144) = t;
                if (t <= zz) {
                    W(s + 0x140) = 0;
                    F(s + 0x154) = zz;
                    F(s + 0x150) = K(0x4B60);
                }
            }
        } else if (in_range != 0) {
            float zz = K(0x4AD0);
            W(s + 0x148) = 0;
            F(s + 0x144) = zz;
            W(s + 0x140) = 0;
            F(s + 0x150) = zz;
            F(s + 0x154) = zz;
            F(s + 0x14C) = zz;
        } else {
            int was = W(s + 0x148);
            W(s + 0x140) = 0;
            if (was == 0) {
                W(s + 0x148) = 1;
                F(s + 0x14C) = K(0x4AE0);
            } else {
                float zz = K(0x4AD0);
                float t = F(s + 0x14C) - K(0x4AE0) / (float)FPS;
                F(s + 0x14C) = t;
                if (t <= zz) {
                    W(s + 0x148) = 0;
                    F(s + 0x150) = zz;
                    F(s + 0x154) = K(0x4B60);
                }
            }
        }
    } else {
        F(s + 0x2FC) = K(0x4AD0);
        func_800037F8(dir);
        float sp = ((float)SB(s + 0x2E0) * K(0x4B50)) / K(0x4AF8) + K(0x4B44);
        if (sp < K(0x4B68) && B(0x8017D468u + B(W(s + 0x60) + 3) * 0xD8 + 0xD2) == 0)
            sp = sp + K(0x4B08);
        sp = sp / K(0x4AF8);
        float x = D[0], y = D[1], z = D[2];
        out[1] = y;
        z = z * sp;
        x = x * sp;
        out[2] = z;
        out[0] = x;
        D[0] = x;
        D[2] = z;
    }
    float speed = func_800037C0(out);
    if (speed > K(0x4B6C))
        speed = K(0x4B6C);
    if (B(ME + 0x87AD) == 2 && speed > K(0x4AE0))
        speed = K(0x4AE0);
    actions[0] = (uint32_t)(act >> 32);
    actions[1] = (uint32_t)act;
    {
        uint32_t z = ZONES;
        for (uint8_t i = 0; i < B(z + 0x7CC); i++) {
            uint32_t b = z + i * 0x7C;
            for (uint8_t j = 0; j < B(b + 0x78); j++) {
                uint32_t c = s + 0xB0 + i * 8 + j;
                if (B(c) != 0)
                    B(c) = B(c) - 1;
            }
        }
    }
    {
        int16_t h = H(s + 0x18);
        if (h > 0)
            UH(s + 0x18) = h - 1;
    }
    (void)T3;
    (void)attack_now;
    return speed;
}
}
