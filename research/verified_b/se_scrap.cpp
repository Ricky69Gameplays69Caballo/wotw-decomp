// SpecialEvents/SE_Scrap: the scrapyard crane / crusher event (0x80072A64..0x80073A40). A crane follows a path (this+0x6C,
// progress this+0xBA8) while the camera tracks it; it drops a scrap entity, waits, and resumes. The crusher zone (state
// this+0xC14, timer this+0xC15) catches players walking into it (this+0xC18 per player), stuns them and throws them out;
// the three crusher plates (animated objects this+0xBF0 / this+0xBF8, frames this+0xC04) open and close.
#include <stdint.h>
extern "C" {

int func_800B6CC8(uint8_t *list, const char *name);                     // PSR_ReturnGeometryFromID
void func_8000C440(uint8_t *list, const char *name);                    // load the arena geometry list
void func_8000C314(uint8_t *anims, const char *name);                   // load the arena animation set
uint32_t func_80029FF0(void);                                          // current game tick
int func_80004C18(int lo, int hi);                                      // DUN_RandomNumber
float func_80004B70(void);                                              // DUN_frand
void func_80079E4C(uint8_t *path, uint32_t spline);                     // bind the crane path
void func_8007A30C(uint8_t *path, uint32_t node, float *prog, float *pos, float *dir);   // place at a path node
int func_8007A3D8(uint8_t *path, float *prog, float *pos, float *dir, float speed); // advance; 0 at the end
void func_8002B37C(uint8_t *camera, uint32_t id);
int func_8002B2E8(uint8_t *camera, uint8_t *pos, uint8_t *target, uint32_t a, uint32_t b);
void func_8002AB00(uint8_t *camera, uint32_t time, uint32_t mode, float amount);   // camera shake
void func_8007B7F4(uint8_t *snd, uint32_t bank, uint32_t id);
void func_8007C274(uint8_t *handle, uint8_t *snd);
void func_8007C2F0(uint8_t *snd);
void func_8007B9D4(uint32_t bank, uint8_t *handle);
void func_8007B9F8(uint32_t bank, uint8_t *handle);
void func_80046768(uint8_t *player_anim, uint32_t anim);
void func_8003B8C8(uint8_t *player, uint32_t a, uint32_t b, uint32_t c, uint32_t d);
void func_8003BEC4(uint8_t *player, float *pos, uint32_t a, uint32_t b, uint32_t c, float x, float y);
void func_8003BBE0(uint8_t *player_state);
void func_80043A90(uint8_t *player, uint32_t a, uint32_t b, float amount);
void func_80043EE8(uint8_t *player, float *push);
void func_800AE684(uint8_t *ctx, uint8_t *anim, uint32_t frame);
int func_80030768(uint8_t *ents, uint32_t a, uint32_t type, float *pos, uint32_t b, void *cb, uint32_t c);

#define MGR (*(uint8_t **)0x801A5B44u)
#define B(p, o) (*(uint8_t *)((uint8_t *)(p) + (o)))
#define H(p, o) (*(uint16_t *)((uint8_t *)(p) + (o)))
#define W(p, o) (*(uint32_t *)((uint8_t *)(p) + (o)))
#define F(p, o) (*(float *)((uint8_t *)(p) + (o)))
#define K(a) (*(const float *)(0x800F0000u + (a)))
#define STR(a) ((const char *)(0x800F0000u + (a)))
#define CAM ((uint8_t *)W(MGR + 0x30000, -0x2788))
#define BANK W(MGR + 0x30000, -0x276C)
#define NPLAYERS B(MGR + 0x30000, -0x278C)
#define TICKS_PER_SEC (*(const uint32_t *)0x800FC960u)

static inline void copy3(void *d, const void *s) {
    W(d, 0) = W(s, 0);
    W(d, 4) = W(s, 4);
    W(d, 8) = W(s, 8);
}

void LoadAndInitialiseData__8CScrapSE(uint8_t *self) {
    func_8000C440(self + 4, STR(0x6438));
    B(self, 0x69) = func_800B6CC8(self + 4, STR(0x6450));
    B(self, 0x68) = func_800B6CC8(self + 4, STR(0x6458));
    B(self, 0x6A) = func_800B6CC8(self + 4, STR(0x6460));
    B(self, 0x6B) = func_800B6CC8(self + 4, STR(0x6468));
    B(self, 0xBE0) = 0xC7;
    func_8000C314(self + 0xBF0, STR(0x6470));
    W(self, 0xBC4) = 1;
}

void func_80072B10(uint8_t *self) {
    uint32_t t, i;
    uint8_t *m;
    W(self, 0xBB4) = 0;
    B(self, 0xBC0) = 0;
    t = func_80029FF0();
    t += func_80004C18(TICKS_PER_SEC * 5, TICKS_PER_SEC * 20);
    F(self, 0x64) = K(0x6488);
    W(self, 0xBBC) = t;
    func_80079E4C(self + 0x6C, W(MGR, 0x4F4));
    func_8007A30C(self + 0x6C, 0, (float *)(self + 0xBA8), (float *)(self + 0x34), (float *)(self + 0x58));
    W(self, 0xBAC) = 0;
    if (B(self, 0xBE0) != 0xC7) {
        func_8002B37C(CAM, B(self, 0xBE0));
        B(self, 0xBE0) = 0xC7;
    }
    m = (uint8_t *)W(MGR, 0x4F8);
    F(self, 0xBE4) = F(m, 0);
    F(self, 0xBEC) = F(m, 0x14);
    if (W(self, 0xBC4) != 0) {
        uint8_t *a = (uint8_t *)W(self, 0xBF8);
        for (i = 0; i != W(self, 0xBF0); i = (uint8_t)(i + 1)) {
            W(self + 0xC04, i * 4) = W(a, 4);
            a += 0x20;
        }
        B(self, 0xC14) = 0;
        for (i = 0; i < NPLAYERS; i = (uint8_t)(i + 1)) {
            W(self + 0xC18, i * 4) = 0;
            W(self + 0xC28, i * 4) = 0;
        }
    }
    W(self, 0xBC8) = 0;
    func_8007B9F8(BANK, self + 0xBCC);
    W(self, 0xBC4) = 1;
}

void func_80072CB0(uint8_t *self) {
    func_8007B9F8(BANK, self + 0xBCC);
}

void func_80072CE4(uint8_t *self) {
    W(self, 0xBB4) = 1;
    if (B(self, 0xBE0) != 0xC7) {
        func_8002B37C(CAM, B(self, 0xBE0));
        B(self, 0xBE0) = 0xC7;
    }
    if (W(self, 0xBC8)) {
        W(self, 0xBC8) = 0;
        func_8007B9D4(BANK, self + 0xBCC);
    }
}

// a player caught in the crusher: stun animation, and either remember it (states 0x17 / 0x18) or knock it down now
static inline void caught(uint8_t *self, uint8_t *obj) {
    uint32_t pi;
    func_80046768(MGR + B(obj, 0) * 0xB400 - 0x26F0, 3);
    pi = B(obj, 0);
    if ((uint32_t)(B(MGR + (pi - 1) * 0xB400 + 0x10000, -0x73A0) - 0x17) <= 1)
        W(self + 0xC28, (pi - 1) * 4) = 1;
    else
        func_8003B8C8(MGR + pi * 0xB400 - 0x10000 + 0x5A5C, 1, 0, 0, 0);
}

// collision callback: obj +0 player number (1-based), +4 radius, +8 position; ofs added to the position
int func_80072D68(uint8_t *self, uint8_t *obj, float *ofs) {
    float p[3], r;
    uint32_t idx;
    int open = 1;
    if (W(self, 0xBB4) != 0) return 0;
    if (B(self, 0xC14) == 0 || (W(self, 0xC14) & 0xFFFF0000u) == 0x01000000u) open = 0;
    idx = B(obj, 0) - 1;
    if (W(self + 0xC18, idx * 4) != 0) return 0;
    copy3(p, obj + 8);
    p[1] = p[1] + ofs[1];
    p[2] = p[2] + ofs[2];
    p[0] = p[0] + ofs[0];
    r = F(obj, 4);
    if (p[1] - r > K(0x648C)) return 0;
    if (p[2] + r > K(0x6490)) return 0;
    if (p[2] - r < K(0x6494)) return 0;
    if (open) {
        uint32_t st = B(self, 0xC14);
        if (st == 1 && p[0] + r < K(0x6498) && p[0] - r > K(0x649C)) {
            W(self + 0xC18, idx * 4) = st;
            caught(self, obj);
            return 0;
        }
        if (p[0] + r > K(0x64A0)) return 0;
        if (p[0] - r < K(0x649C)) return 0;
        p[0] = p[0] - K(0x64A4);
        func_8003BEC4(MGR + B(obj, 0) * 0xB400 - 0x10000 + 0x5A5C, p, 0, 0, 1, K(0x649C), K(0x649C));
        return 0;
    }
    if (p[0] + r > K(0x64A8)) return 0;
    if (p[0] - r < K(0x649C)) return 0;
    {
        uint8_t snd[0x20];
        func_8007B7F4(snd, BANK, 3);
        func_8007C2F0(snd);
    }
    B(self, 0xC15) = 0;
    B(self, 0xC14) = 1;
    W(self + 0xC18, (B(obj, 0) - 1) * 4) = 1;
    func_8002AB00(CAM, (TICKS_PER_SEC << 2) & 0xFFFC, 3, K(0x64AC));
    caught(self, obj);
    return 0;
}

static inline void follow_clamp(uint8_t *self) {
    copy3(self + 0x40, self + 0x34);
    if (F(self, 0x44) > K(0x64D4)) F(self, 0x44) = K(0x64D4);
    if (F(self, 0x40) < K(0x64D8)) F(self, 0x40) = K(0x64D8);
    if (F(self, 0x48) < K(0x64D8)) F(self, 0x48) = K(0x64D8);
    if (F(self, 0x40) > F(self, 0xBE4)) F(self, 0x40) = F(self, 0xBE4);
    if (F(self, 0x48) > F(self, 0xBEC)) F(self, 0x48) = F(self, 0xBEC);
    F(self, 0x38) = F(self, 0x38) + K(0x64DC);
}

static inline void track_camera(uint8_t *self, float on, float off) {
    if (F(self, 0xBA8) > on && B(self, 0xBE0) == 0xC7) B(self, 0xBE0) = func_8002B2E8(CAM, self + 0x40, self + 0x40, 1, 0);
    if (F(self, 0xBA8) > off && B(self, 0xBE0) != 0xC7) {
        func_8002B37C(CAM, B(self, 0xBE0));
        B(self, 0xBE0) = 0xC7;
    }
}

void func_8007317C(uint8_t *self) {
    float v[4];                 // push vector / drop position; also the sound descriptor in state 0 (same stack slot)
    uint8_t snd[0x10];
    uint8_t *snd0 = (uint8_t *)v;
    uint32_t i, st;
    uint8_t *a;
    if (W(self, 0xBB4) != 0) return;
    st = B(self, 0xC14);
    if (st == 1) {
        for (i = 0; i != 4; i = (uint8_t)(i + 1))
            if (W(self + 0xC04, i * 4) == 0) W(self + 0xC04, i * 4) = 1;
        B(self, 0xC15) = B(self, 0xC15) + 1;
        if (B(self, 0xC15) == 0xBE) {
            B(self, 0xC14) = 2;
            B(self, 0xC15) = 0;
            for (i = 0; i < NPLAYERS; i = (uint8_t)(i + 1)) {
                uint32_t pb = i * 0xB400;
                if (W(MGR + pb + 0x10000, -0x4758) != 0 && W(self + 0xC18, i * 4) != 0) {
                    func_8003BBE0(MGR + pb + 0x520 + 0x93C);
                    func_80043A90(MGR + pb + 0x520, 1, 1, K(0x64BC));
                }
            }
        }
    } else if (st == 2) {
        B(self, 0xC15) = B(self, 0xC15) + 1;
        if (B(self, 0xC15) == 0x2D) B(self, 0xC14) = 0;
        if (B(self, 0xC15) == 0x1E) {
            for (i = 0; i < NPLAYERS; i = (uint8_t)(i + 1)) {
                uint32_t pb = i * 0xB400;
                if (W(MGR + pb + 0x10000, -0x4758) != 0 && W(self + 0xC18, i * 4) != 0) {
                    copy3(v, STR(0x64B0));
                    v[0] = v[0] + (func_80004B70() - K(0x64C0));
                    v[2] = v[2] + (func_80004B70() - K(0x64C0));
                    W(self + 0xC18, i * 4) = 0;
                    func_80043EE8(MGR + pb + 0x520, v);
                }
            }
        }
    }
    for (i = 0; i < NPLAYERS; i = (uint8_t)(i + 1)) {
        if (W(self + 0xC28, i * 4) != 0 && (uint32_t)(B(MGR + i * 0xB400 + 0x10000, -0x73A0) - 0x17) > 1) {
            W(self + 0xC28, i * 4) = 0;
            func_8003B8C8(MGR + i * 0xB400 + 0xE5C, 1, 0, 0, 0);
        }
    }
    a = (uint8_t *)W(self, 0xBF8);
    for (i = 0; i != W(self, 0xBF0); i = (uint8_t)(i + 1)) {
        func_800AE684((uint8_t *)W(MGR + 0x30000, -0x2784) + 0x201C, a, W(self + 0xC04, i * 4));
        if (W(self + 0xC04, i * 4) != 0) {
            uint32_t lo, hi, f;
            if (i <= 1) {
                lo = W(a, 4);
                hi = W(a, 8);
            } else if (B(self, 0xC14) == 1) {
                lo = 0x11;
                hi = 0x1E;
            } else {
                hi = W(a, 8);
                lo = 0;
            }
            f = W(self + 0xC04, i * 4) + 1;
            W(self + 0xC04, i * 4) = f;
            if (f == hi) W(self + 0xC04, i * 4) = lo;
        }
        a += 0x20;
    }
    switch (B(self, 0xBC0)) {
    case 0:
        if (func_80029FF0() >= W(self, 0xBBC) && W(MGR + 0x30000, -0x2764) == 0) {
            B(self, 0xBC0) = 1;
            W(self, 0xBC8) = 1;
            func_8007B7F4(snd0, BANK, 6);
            func_8007C274(self + 0xBCC, snd0);
            func_8007C2F0(snd0);
        }
        break;
    case 1:
        func_8007A3D8(self + 0x6C, (float *)(self + 0xBA8), (float *)(self + 0x34), (float *)(self + 0x58), K(0x64C0));
        track_camera(self, K(0x64C4), K(0x64C8));
        if (F(self, 0xBA8) > K(0x64BC)) {
            float r;
            B(self, 0xBC0) = 2;
            __asm__("fmadds %0,%1,%2,%3" : "=f"(r) : "f"(func_80004B70()), "f"(K(0x64CC)), "f"(K(0x64D0)));
            F(self, 0xBB0) = r;
        }
        follow_clamp(self);
        break;
    case 2: {
        int more = func_8007A3D8(self + 0x6C, (float *)(self + 0xBA8), (float *)(self + 0x34), (float *)(self + 0x58), K(0x64C0));
        track_camera(self, K(0x64E0), K(0x64E4));
        follow_clamp(self);
        if (W(self, 0xBAC) == 0 && F(self, 0xBA8) >= F(self, 0xBB0)) B(self, 0xBC0) = 3;
        if (more == 0) {
            uint8_t *vt;
            W(self, 0xBC8) = 0;
            func_8007B9D4(BANK, self + 0xBCC);
            W(self, 0xBC4) = 0;
            vt = (uint8_t *)W(self, 0);
            ((void (*)(uint8_t *))W(vt, 0x1C))(self + (int16_t)H(vt, 0x18));   // virtual Reset()
        }
        break;
    }
    case 3: {
        uint8_t *ent;
        double d, lim = *(const double *)0x800F64F0u;
        uint32_t frames;
        int e;
        W(self, 0xBAC) = 1;
        copy3(v, self + 0x4C);
        e = func_80030768((uint8_t *)W(MGR + 0x30000, -0x2784), 0, 3, v, 0, (void *)0x8007283Cu, 3);
        ent = (uint8_t *)W(MGR + 0x30000, -0x2784) + e * 0x1BB0 + 0x22AC;
        F(ent, 0x1B68) = K(0x64D8);
        F(ent, 0x1B64) = K(0x64E8);
        B(ent, 0x1BA4) = 6;
        B(ent, 0x1BA9) = 2;
        F(ent, 0x1B60) = K(0x64D8);
        d = F(self, 0x38);
        if (d >= lim) frames = (uint32_t)(int)(d - lim) ^ 0x80000000u;
        else frames = (uint32_t)(int)d;
        W(self, 0xBB8) = frames / 3;
        func_8007B7F4(snd, BANK, 7);
        func_8007C2F0(snd);
        B(self, 0xBC0) = 4;
        break;
    }
    case 4:
        if (W(self, 0xBB8) != 0) W(self, 0xBB8) = W(self, 0xBB8) - 1;
        else B(self, 0xBC0) = 2;
        break;
    }
    F(self, 0x64) = F(self, 0x64) + K(0x64F8);
}
}
