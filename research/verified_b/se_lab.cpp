// SpecialEvents/SE_Lab: the laboratory arena event (0x8006FA90..0x800700AC). Four vents fire on randomised timers (this+0xC,
// relative to the event clock at this+8): while a vent is active a player inside its radius is hit, the update spawns the
// vent effect (CreateEffect type 0x2B) when a vent starts and re-arms it 0x28 ticks later, and every animated object
// (this+0x20 count, records of 0x20 at this+0x28) advances its frame (this+0x34) between its first / last frame.
#include <stdint.h>
extern "C" {

int func_800B6CC8(uint8_t *list, const char *name);                     // PSR_ReturnGeometryFromID
void func_8000C314(uint8_t *anims, const char *name);                   // load the arena animation set
uint32_t func_80029FF0(void);                                          // current game tick
int func_80004C18(int lo, int hi);                                      // DUN_RandomNumber
float func_800037C0(float *v);                                          // MATHS_VectorMagnitude
void func_80043F08(uint8_t *player);                                    // hit the player
void func_8007B7F4(uint8_t *snd, uint32_t bank, uint32_t id);           // prepare a sound
void func_8007C2F0(uint8_t *snd);                                       // play it
void func_800AE684(uint8_t *ctx, uint8_t *anim, uint32_t frame);        // pose an animated object
void func_8004DFCC(uint8_t *sfx, uint32_t type, float *pos, float scale, uint32_t player, uint8_t *mat, uint32_t alt, void *data);

#define MGR (*(uint8_t **)0x801A5B44u)
#define B(p, o) (*(uint8_t *)((uint8_t *)(p) + (o)))
#define W(p, o) (*(uint32_t *)((uint8_t *)(p) + (o)))
#define F(p, o) (*(float *)((uint8_t *)(p) + (o)))
#define TICKS_PER_SEC (*(const uint32_t *)0x800FC960u)
#define VENTS ((const float *)0x800F623Cu)      // 4 vent positions
#define K(a) (*(const float *)(a))

static inline void copy3(void *d, const void *s) {
    W(d, 0) = W(s, 0);
    W(d, 4) = W(s, 4);
    W(d, 8) = W(s, 8);
}

void LoadAndInitialiseData__6CLabSE(uint8_t *self) {
    B(self, 0x1C) = func_800B6CC8(MGR + 0x1E0, (const char *)0x800F6214u);
    B(self, 0x1D) = func_800B6CC8(MGR + 0x1E0, (const char *)0x800F621Cu);
    B(self, 0x1E) = func_800B6CC8(MGR + 0x1E0, (const char *)0x800F6224u);
    func_8000C314(self + 0x20, (const char *)0x800F622Cu);
}

void func_8006FB14(uint8_t *self) {
    uint32_t i, t;
    uint8_t *anim;
    B(self, 4) = 1;
    B(self, 5) = 0;
    t = func_80029FF0();
    W(self, 8) = t + func_80004C18(TICKS_PER_SEC * 5, TICKS_PER_SEC * 10);
    for (i = 0; i != 4; i = (uint8_t)(i + 1))
        W(self + 0xC, i * 4) = W(self, 8) + func_80004C18(1, 0x14) + 0x28;
    anim = (uint8_t *)W(self, 0x28);
    for (i = 0; i != W(self, 0x20); i = (uint8_t)(i + 1)) {
        W(self + 0x34, i * 4) = W(anim, 4);
        W(self + 0x54, i * 4) = 0;
        anim += 0x20;
    }
}

// player collision: obj +0 player index, +4 radius, +8 position; ofs is added to the position
int func_8006FBF4(uint8_t *self, uint8_t *obj, float *ofs) {
    float p[3], vents[12], d[3];
    uint32_t t, i;
    copy3(p, obj + 8);
    p[1] = p[1] + ofs[1];
    p[2] = p[2] + ofs[2];
    p[0] = p[0] + ofs[0];
    t = func_80029FF0();
    for (i = 0; i < 12; i++) W(vents, i * 4) = W(VENTS, i * 4);
    for (i = 0; i != 4; i = (uint8_t)(i + 1)) {
        uint32_t s = W(self + 0xC, i * 4);
        if (t > s && t < s + 0x28) {
            copy3(d, p);
            d[0] = d[0] - vents[i * 3];
            d[1] = d[1] - vents[i * 3 + 1];
            d[2] = d[2] - vents[i * 3 + 2];
            d[1] = K(0x800F626Cu);
            if (func_800037C0(d) < F(obj, 4) * K(0x800F6270u))
                func_80043F08(MGR + B(obj, 0) * 0xB400 - 0x10000 + 0x5120);
        }
    }
    return 0;
}

void func_8006FDC4(uint8_t *self) {
    uint8_t snd[0x20];
    float pos[6], vents[12];
    uint32_t t = func_80029FF0(), i, state;
    uint8_t *anim;
    if ((int32_t)t == (int32_t)W(self, 8) && W(MGR + 0x30000, -0x2764) == 0) {
        B(self, 4) = 0;
        func_8007B7F4(snd, W(MGR + 0x30000, -0x276C), 0xB);
        func_8007C2F0(snd);
        func_8007B7F4(snd, W(MGR + 0x30000, -0x276C), 8);
        func_8007C2F0(snd);
    }
    state = B(self, 4);
    if (state == 0) {
        B(self, 5) = B(self, 5) + 1;
        if (B(self, 5) > 0x28) {
            uint32_t t2;
            B(self, 5) = state;
            B(self, 4) = 1;
            t2 = func_80029FF0();
            W(self, 8) = t2 + func_80004C18(TICKS_PER_SEC * 8, TICKS_PER_SEC * 15);
        }
    } else if (state == 1) {
        B(self, 5) = 0;
    }
    for (i = 0; i < 6; i++) W(pos, i * 4) = W(0x800F6274u, i * 4);
    for (i = 0; i < 12; i++) W(vents, i * 4) = W(VENTS, i * 4);
    for (i = 0; i != 4; i = (uint8_t)(i + 1)) {
        uint32_t s = W(self + 0xC, i * 4);
        if ((int32_t)t == (int32_t)s || (int32_t)t == (int32_t)(s + 0x14))
            func_8004DFCC((uint8_t *)W(MGR + 0x30000, -0x2778), 0x2B, pos + (i >> 1) * 3, K(0x800F628Cu), (uint8_t)(i + 1), 0, 0,
                          vents + i * 3);
        else if ((int32_t)t == (int32_t)(s + 0x28))
            W(self + 0xC, i * 4) = W(self, 8) + func_80004C18(1, 0x14) + 0x28;
    }
    anim = (uint8_t *)W(self, 0x28);
    for (i = 0; i != W(self, 0x20); i = (uint8_t)(i + 1)) {
        uint32_t f;
        func_800AE684((uint8_t *)W(MGR + 0x30000, -0x2784) + 0x201C, anim, W(self + 0x34, i * 4));
        f = W(self + 0x34, i * 4);
        if (f != W(anim, 4)) {
            f++;
            W(self + 0x34, i * 4) = f;
            if (f == W(anim, 8)) W(self + 0x34, i * 4) = W(anim, 4);
            W(self + 0x54, i * 4) = 0;
        } else if (W(self + 0x54, i * 4) != 0) {
            W(self + 0x34, i * 4) = f + 1;
        }
        anim += 0x20;
    }
}
}
