// CPlayerAnim::DoesAttackConnect (0x80036B48). The attack's strike point (+0x8A4, radius +0x8BC) is the attack
// joint (+0x89C) for thrown moves (kinds 0x1C / 0x1D at +0x7E04), the held scenery object while carrying one, or the
// limb position +0x7D60 + limb * 0xC; when it reaches the opponent (W(W(+0x848)), position +0xB300, radius +0xAFD0)
// and the opponent is not blocking (0x8003C0AC), the hit reaction is chosen: the damage (move strength table
// 0x8017DDC0 by attack level +0x92C, with a 100-based bonus for counters, x1.5 while powered up) and reaction
// (0x8017DDB0 / 0x8017DDB8), or for a scenery weapon the arena / object / level table 0x8017DDC6 with level boosts
// and the weapon kind (spiked 3 / blunt 2). Guards, invulnerable or already-reacting opponents reduce it, then the
// damage is applied (0x8004746C), the reaction flags, knockback (table 0x8017E3E0 / 0x8017E3EC, 0x1C bytes per
// reaction, mirrored for swung weapons) and sounds are set, the attack's combo bookkeeping updated (+0x92B, +0x93E,
// +0x940, +0x941) and a carried, breaking object is dropped. Finally any scenery object struck this frame (+0x87AC)
// is damaged or knocked over. Returns 1 when the attack connected or was blocked.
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
#define ENV W(MGR + 0x2D87C)
#define OPP W(W(a + 0x848))

extern "C" {
int func_8003C0AC(uint32_t guard, int low);
int func_800457A4(uint32_t carry);
float func_800037C0(float *v);                                  // length
void func_800037F8(float *v);                                   // normalise
int func_80036A04(void *self);
void func_8007B7F4(void *snd, uint32_t bank, int id);
void func_8007B844(void *snd, uint32_t bank, int id);
void func_8007C2F0(void *snd);
void func_80056688(uint32_t sfx, int id);
void func_8004746C(uint32_t health, uint32_t damage);
void func_80047590(uint32_t health, int a);
void func_80044B7C(uint32_t carry, int a);
void func_80037D40(void *self, float t);
int func_80031790(uint32_t env, int obj);
void func_80046FC4(uint32_t health, float t);
int func_800406D0(uint32_t player, uint32_t pos, float range);
void func_80030E64(uint32_t env, int obj, int state, int a);
void func_800316AC(uint32_t env, int who, int obj, float *push);

static inline float fmadds(float a, float b, float c) {
    float r;
    __asm__("fmadds %0, %1, %2, %3" : "=f"(r) : "f"(a), "f"(b), "f"(c));
    return r;
}

static inline uint32_t slw1(uint32_t n) {
    return (n & 0x20) ? 0 : 1u << (n & 0x1F);
}

int DoesAttackConnect__11CPlayerAnim(uint8_t *self) {
    uint32_t a = (uint32_t)self;
    if (OPP == 0)
        return 0;
    int low = 0;
    uint8_t level = B(a + 0x92C);
    if (!(W(a + 0x7DFC) & 0x200)) {
        uint8_t prev = B(a + 0x92B);
        if ((prev == 0 && level == 1) || (prev == 1 && level == 2))
            low = 1;
    }
    int heavy = 0, spiked = 0, blunt = 0;
    int blocked = func_8003C0AC(OPP + 0x93C, low);
    uint32_t joint = W(a + 0x89C);
    float dir[3], v[3];
    volatile float *D = dir, *V = v;
    D[0] = F(OPP + 0xB300) - F(joint);
    int stunned = (W(OPP + 0x8738) >> 8) & 1;
    D[1] = F(OPP + 0xB304) - F(joint + 4);
    D[2] = F(OPP + 0xB308) - F(joint + 8);
    uint32_t me = W(a + 0x834);
    if ((uint32_t)(B(a + 0x7E04) - 0x1C) <= 1) {
        float pad = K(0x3ED8);
        F(a + 0x8A4) = F(joint);
        F(a + 0x8A8) = F(joint + 4);
        F(a + 0x8AC) = F(joint + 8);
        F(a + 0x8BC) = F(me + 0xAFD0) + pad;
    } else if (func_800457A4(me + 0x8770) != 0) {
        uint32_t o = ENV + B(W(a + 0x834) + 0x87AE) * 0x1BB0 + 0x22AC + 0x1B6C;
        float r = K(0x3EDC);
        F(a + 0x8A4) = F(o);
        F(a + 0x8A8) = F(o + 4);
        F(a + 0x8BC) = r;
        F(a + 0x8AC) = F(o + 8);
    } else {
        uint32_t l = B(a + 0x7E05) * 0xC;
        float r = K(0x3EE0);
        F(a + 0x8A4) = F(a + 0x7D60 + l);
        F(a + 0x8A8) = F(a + 0x7D64 + l);
        F(a + 0x8BC) = r;
        F(a + 0x8AC) = F(a + 0x7D68 + l);
    }
    V[0] = F(a + 0x8A4) - F(OPP + 0xB300);
    V[1] = F(a + 0x8A8) - F(OPP + 0xB304);
    V[2] = F(a + 0x8AC) - F(OPP + 0xB308);
    float dist = func_800037C0(v);
    int hit = dist <= F(a + 0x8BC) + F(OPP + 0xAFD0);
    me = W(a + 0x834);
    int target = B(me + 0x87AE);
    if (B(W(a + 0x84C) + 3) == 9)
        target = 0x63;
    int result;
    if (hit && blocked == 0) {
        uint32_t o = OPP;
        uint32_t l = B(a + 0x7E05) * 0xC;
        V[0] = F(a + 0x7D60 + l) - F(o + 0x86FC);
        V[1] = F(a + 0x7D64 + l) - F(o + 0x8700);
        V[2] = F(a + 0x7D68 + l) - F(o + 0x8704);
        float near0 = func_800037C0(v);
        l = B(a + 0x7E05) * 0xC;
        V[0] = F(a + 0x7D60 + l) - F(o + 0x86F0);
        V[1] = F(a + 0x7D64 + l) - F(o + 0x86F4);
        V[2] = F(a + 0x7D68 + l) - F(o + 0x86F8);
        float near1 = func_800037C0(v);
        func_800037F8(dir);
        float push = K(0x3ED8);
        D[0] = D[0] * push;
        D[1] = D[1] * push;
        D[2] = D[2] * push;
        int counter = func_80036A04(self);
        float damage;
        uint32_t reaction;
        if (target == 0x63) {
            uint8_t lv = B(a + 0x92C);
            damage = (float)B(0x8017DDC0u + lv);
            if (counter != 0) {
                float k = K(0x3EF0);
                damage = fmadds(damage / k, k, damage);
            }
            if (W(W(a + 0x834) + 0x87D8) != 0) {
                damage = damage * K(0x3EF4);
                reaction = B(0x8017DDB8u + lv);
            } else {
                reaction = B(0x8017DDB0u + lv);
            }
            uint32_t m2 = W(a + 0x834);
            W(m2 + 0xB3E0) = W(m2 + 0xB3E0) | 0x400000;
            W(OPP + 0xB3E0) = W(OPP + 0xB3E0) | 0x400000;
            if (B(W(MGR + 0x518) + 0x5BD) == 0xA && (reaction == 2 || reaction == 7)) {
                uint8_t snd[16];
                func_8007B7F4(snd, W(MGR + 0x2D894), 3);
                func_8007C2F0(snd);
            }
            if (reaction == 2)
                reaction = counter == 0 ? 0xE : 0xF;
        } else {
            uint32_t td = W(ENV + 0x3E40 + target * 0x1BB0);
            uint8_t lv = B(a + 0x92C);
            reaction = B(0x8017DDC6u + lv + B(td + 0x85) * 6 + B(W(MGR + 0x518) + 0x5BD) * 0x78);
            damage = K(0x3EDC);
            if (W(W(a + 0x834) + 0x87D8) != 0)
                damage = damage * K(0x3EF4);
            int boosted = 0;
            if (lv == 2 || lv == 3) {
                boosted = 1;
                damage = damage * K(0x3EF4);
            } else if (lv == 4) {
                damage = damage + damage;
                boosted = 1;
                heavy = 1;
            }
            if (boosted) {
                uint8_t kind = B(td + 0x7B);
                if (kind == 3)
                    spiked = 1;
                else if (kind == 2)
                    blunt = 1;
            }
        }
        uint32_t table;
        if (W(OPP + 0x87D8) != 0) {
            if (W(W(a + 0x834) + 0x87D8) == 0 && reaction != 0xA) {
                damage = K(0x3EF8);
                reaction = 0;
                heavy = 0;
            }
            table = 0x8017E3E0u + reaction * 0x1C;
        } else if (stunned && W(W(a + 0x834) + 0x87D8) == 0 && B(a + 0x92C) != 4 &&
                   (B(a + 0x92C) != 2 || func_800457A4(W(a + 0x834) + 0x8770) == 0)) {
            float k = K(0x3EF0), cut = K(0x3EFC);
            table = 0x8017E3ECu + reaction * 0x1C;
            reaction = 0xA;
            heavy = 0;
            damage = damage - (damage / k) * cut;
        } else {
            table = 0x8017E3E0u + reaction * 0x1C;
        }
        if (B(OPP + 0xB36C) == 1 && reaction != 0xA) {
            damage = K(0x3EF8);
            table = 0x8017E3E0u;
            reaction = 0;
            heavy = 0;
            func_80056688(W(MGR + 0x2D888), B(OPP + 0xB382));
        }
        func_8004746C(W(a + 0x834) + 0x87BC, (uint16_t)(int)damage);
        func_80047590(OPP + 0x87BC, 0);
        if (heavy)
            func_80044B7C(W(a + 0x834) + 0x8770, 0);
        if (reaction != 0xA) {
            uint32_t bit = W(0x8017E3E0u + reaction * 0x1C + 0x18);
            if (bit == 0xFF)
                bit = near1 < near0 ? 0 : 1;
            W(OPP + 0x8730) = W(OPP + 0x8730) | slw1(bit);
        }
        func_80037D40(self, K(0x3EF8));
        float tx = F(table), ty = F(table + 4), tz = F(table + 8);
        if (spiked) {
            if (B(0x8017D468u + B(W(a + 0x84C) + 3) * 0xD8 + 0xD2) == 0) {
                W(OPP + 0x8730) = W(OPP + 0x8730) | 0x40000000;
                F(OPP + 0xB2DC) = D[2] * tz;
                F(OPP + 0xB2E0) = ty;
                F(OPP + 0xB2E4) = -D[0] * tx;
            } else {
                W(OPP + 0x8730) = W(OPP + 0x8730) | 0x20000000;
                F(OPP + 0xB2DC) = -D[2] * tz;
                F(OPP + 0xB2E0) = ty;
                F(OPP + 0xB2E4) = D[0] * tx;
            }
        } else if (blunt) {
            W(OPP + 0x8730) = W(OPP + 0x8730) | 0x80000000;
            F(OPP + 0xB2DC) = -D[2] * tz;
            F(OPP + 0xB2E0) = ty;
            F(OPP + 0xB2E4) = -D[0] * tx;
        } else {
            F(OPP + 0xB2DC) = D[0] * tx;
            F(OPP + 0xB2E0) = ty;
            F(OPP + 0xB2E4) = D[2] * tz;
        }
        if (func_800457A4(W(a + 0x834) + 0x8770) == 1 && stunned == 0) {
            if (func_80031790(ENV, B(W(a + 0x834) + 0x87AE)) == 1)
                func_80044B7C(W(a + 0x834) + 0x8770, 0);
        }
        func_80046FC4(W(a + 0x834) + 0x87BC, K(0x3F00));
        uint8_t snd[16];
        if (target == 0x63) {
            if (!(W(a + 0x7DFC) & 4)) {
                func_8007B844(snd, W(MGR + 0x2D894), 0xF);
                func_8007C2F0(snd);
                W(a + 0x7DFC) = W(a + 0x7DFC) | 4;
            }
        } else {
            uint32_t td = W(ENV + target * 0x1BB0 + 0x3E40);
            func_8007B7F4(snd, W(MGR + 0x2D894), H(td + 0x74));
            func_8007C2F0(snd);
        }
        uint8_t lv = B(a + 0x92C);
        uint32_t fps = FPS;
        B(a + 0x941) = lv;
        B(a + 0x940) = B(a + 0x7E05);
        B(a + 0x92B) = lv;
        UH(a + 0x93E) = fps / 25;
        if (target != 0x63 && (uint8_t)(lv - 2) <= 2) {
            uint32_t o2 = OPP;
            if (B(o2 + 0xB3EC) != 0)
                UH(o2 + 0x873E) = FPS * 0xC;
        }
        result = 1;
    } else {
        result = blocked != 0;
    }
    me = W(a + 0x834);
    uint8_t struck = B(me + 0x87AC);
    if (struck != 0x63) {
        uint32_t obj = ENV + struck * 0x1BB0 + 0x22AC;
        if (B(obj + 0x1BA4) == 3 && !(W(W(a + 0x7DF0)) & 0x20) &&
            func_800406D0(me, obj + 0x1B6C, F(0x801A5C38u)) != 0) {
            if (func_800457A4(W(a + 0x834) + 0x8770) != 0) {
                func_80030E64(ENV, B(W(a + 0x834) + 0x87AC), 8, 1);
            } else if (target == 0x63) {
                if ((uint32_t)(B(a + 0x7E04) - 3) <= 2) {
                    uint32_t m2 = W(a + 0x834);
                    float shove[3];
                    volatile float *S = shove;
                    S[1] = K(0x3EF8);
                    S[0] = F(m2 + 0xB2E8);
                    S[2] = F(m2 + 0xB2F0);
                    func_800316AC(ENV, B(W(a + 0x84C) + 2), B(m2 + 0x87AC), shove);
                } else {
                    func_80030E64(ENV, B(W(a + 0x834) + 0x87AC), 8, 1);
                }
            }
        }
    }
    if (result == 1) {
        uint32_t m2 = W(a + 0x834);
        if (B(m2 + 0xB3EC) != 0) {
            float zero = K(0x3EF8);
            F(m2 + 0x924) = zero;
            F(W(a + 0x834) + 0x928) = zero;
        }
    }
    return result;
}
}
