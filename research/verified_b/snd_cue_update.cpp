// Sound-cue sequencer step (0x800BD8D0, func_800BD8D0). A cue instance walks the step table of its definition (+0x08):
// when the step delay (+0x94) runs out it either spawns a nested cue (step word 0 != 0) or starts the step's sample
// (randomised pitch +0x120 / volume +0xDC), in play mode 4 (+0x8C) all layers at once with per-layer delays (+0x98). When
// every voice has finished it picks the next step by the definition's order mode (0 sequential-once, 1 sequential,
// 2 random without repeat, 3 looping, 4 layered) and schedules it. Returns 1 while the cue is still busy, 0 when it is done.
#include <stdint.h>
extern "C" {

void *func_800BD694(uint32_t bank, uint32_t id, uint32_t a, uint32_t b, uint32_t c);   // look up nested cue
uint8_t *func_800BF4F8(void *def);                                    // start nested cue instance
uint32_t func_800C316C(uint32_t bank, uint32_t sample, uint32_t a, void *cb, uint8_t *owner, uint32_t layer);   // start voice
void func_800C57C0(uint32_t voice, uint32_t a, void *b);               // 3D position
void func_800C5710(uint32_t voice, float a, float b);                  // fade
float func_800BEC64(float lo, float hi);                               // random float in range
void func_800C5634(uint32_t voice, float pitch);                       // set pitch
void func_800C5590(uint32_t voice, float vol);                         // set volume
void func_800C57BC(uint32_t voice, float pan);                         // set pan
uint32_t func_800BFEB8(void);                                          // random
void func_800BEDA4(uint8_t *cue);                                      // per-step update
int func_800C4220(uint32_t voice);                                     // voice still playing
void func_800BE838(uint8_t *cue);                                      // stop
int32_t func_800BED5C(int32_t lo, int32_t hi);                         // random int in range
int func_800BD8D0(uint8_t *cue);

#define W(p, off) (*(uint32_t *)((uint8_t *)(p) + (off)))
#define B(p, off) (*(uint8_t *)((uint8_t *)(p) + (off)))
#define F(p, off) (*(float *)((uint8_t *)(p) + (off)))
#define gFrameTicks (*(int32_t *)0x80259D70u)
#define K_NOFADE (*(float *)0x800F8988u)
#define K_ONE (*(float *)0x800F898Cu)
#define CB_VOICE ((void *)0x800BEB24u)
#define VOICE(cue, i) W(W(cue, 0x18) + 0x2C, (i) * 4)

static inline float randOrOne(uint8_t *step, uint32_t lo, uint32_t hi) {
    float one = K_ONE;
    if (F(step, lo) != one || F(step, hi) != one) return func_800BEC64(F(step, lo), F(step, hi));
    return one;
}

int func_800BD8D0(uint8_t *cue) {
    uint32_t sel = 0xFF;
    uint8_t *step;
    uint32_t k;
    uint8_t *grp;

top:
    if ((int32_t)W(cue, 0x94) == -1) goto check_voices;
    W(cue, 0x94) = (int32_t)W(cue, 0x94) - gFrameTicks;
    if ((int32_t)W(cue, 0x94) > 0) return 1;
    W(cue, 0x94) = 0xFFFFFFFFu;
    step = (uint8_t *)W(cue, 0x24);
    if (W(step, 0) != 0) {
        uint8_t *child = func_800BF4F8(func_800BD694(W(W(cue, 8), 0x80), W(step, 4), W(cue, 0x14), W(cue, 0x10), 0));
        W(cue, 0x70) = (uint32_t)child;
        W(child, 0x18) = W(cue, 0x18);
        cue = (uint8_t *)W(cue, 0x70);
        goto top;
    }

    if (W(W(cue, 0x18), 0x2C) != 0) {
        uint32_t v;
        if (W(W(cue, 8), 0x8C) == 4) goto layered;
        v = func_800C316C(W(W(W(cue, 8), 0x80), 0x18), W(step, 4), W(cue, 0x14), CB_VOICE, cue, 0);
        W(W(cue, 0x18), 0x2C) = v;
        v = W(W(cue, 0x18), 0x2C);
        if (!v) return 0;
        if (W(cue, 4)) func_800C57C0(v, W(cue, 0x180), cue + 0x184);
        if (F(cue, 0x164) != K_NOFADE) func_800C5710(W(cue, 0x2C), F(cue, 0x160), F(cue, 0x164));
        step = (uint8_t *)W(cue, 0x24);
        F(cue, 0x120) = randOrOne(step, 0x1C, 0x20);
        func_800C5634(W(W(cue, 0x18), 0x2C), F(cue, 0x11C) * F(cue, 0x120));
        F(cue, 0xDC) = randOrOne(step, 0xC, 0x10);
        func_800C5590(VOICE(cue, W(cue, 0x6C)), F(cue, 0x8C) * F(cue, 0x7C) * F(cue, 0xDC) * F(cue, 0xD8));
        func_800C57BC(VOICE(cue, W(cue, 0x6C)), F(cue, 0x170));
        goto after_pick;
    } else {
        uint32_t v;
        if (W(W(cue, 8), 0x8C) == 4) goto layered;
        v = func_800C316C(W(W(W(cue, 8), 0x80), 0x18), W(step, 4), W(cue, 0x14), CB_VOICE, cue, 0);
        W(W(cue, 0x18), 0x2C) = v;
        v = W(W(cue, 0x18), 0x2C);
        if (!v) return 0;
        if (W(cue, 4)) func_800C57C0(v, W(cue, 0x180), cue + 0x184);
        if (F(cue, 0x164) != K_NOFADE) func_800C5710(W(cue, 0x2C), F(cue, 0x160), F(cue, 0x164));
        step = (uint8_t *)W(cue, 0x24);
        W(cue, 0x6C) = 1;
        F(cue, 0x120) = randOrOne(step, 0x1C, 0x20);
        func_800C5634(W(W(cue, 0x18), 0x2C), F(cue, 0x11C) * F(cue, 0x120));
        F(cue, 0xDC) = randOrOne(step, 0xC, 0x10);
        func_800C5590(VOICE(cue, W(cue, 0x6C)), F(cue, 0x8C) * F(cue, 0x7C) * F(cue, 0xDC) * F(cue, 0xD8));
        func_800C57BC(VOICE(cue, W(cue, 0x6C)), F(cue, 0x170));
        goto random_mode;
    }

layered: {
        uint32_t n = B(W(cue, 8), 0x97);
        int32_t lo = -1;
        for (k = 0; k < n; k = (k + 1) & 0xFF) {
            int32_t t = W(cue, 0x98 + k * 4);
            if (t != -1 && (lo == -1 || t < lo)) lo = t;
        }
        if (lo == -1) goto random_mode;
        for (k = 0; k < B(W(cue, 8), 0x97); k = (k + 1) & 0xFF) {
            int32_t t = W(cue, 0x98 + k * 4);
            if (t == -1) continue;
            t -= lo;
            W(cue, 0x98 + k * 4) = t;
            if (t > 0) {
                if ((int32_t)W(cue, 0x94) == -1 || (int32_t)W(cue, 0x94) > t) W(cue, 0x94) = t;
                continue;
            }
            W(cue, 0x24) = W(W(cue, 8), 0x7C) + k * 0x24;
            W(cue, 0x98 + k * 4) = 0xFFFFFFFFu;
            VOICE(cue, W(cue, 0x6C)) = func_800C316C(W(W(W(cue, 8), 0x80), 0x18), W(W(cue, 0x24), 4), W(cue, 0x14), CB_VOICE, cue, k);
            if (!VOICE(cue, W(cue, 0x6C))) return 0;
            if (F(cue, 0x164) != K_NOFADE) func_800C5710(W(cue, 0x2C + W(cue, 0x6C) * 4), F(cue, 0x160), F(cue, 0x164));
            if (W(cue, 4)) func_800C57C0(VOICE(cue, W(cue, 0x6C)), W(cue, 0x180), cue + 0x184);
            step = (uint8_t *)W(cue, 0x24);
            F(cue, 0x120 + k * 4) = randOrOne(step, 0x1C, 0x20);
            func_800C5634(VOICE(cue, W(cue, 0x6C)), F(cue, 0x11C) * F(cue, 0x120 + k * 4));
            F(cue, 0xDC + k * 4) = randOrOne(step, 0xC, 0x10);
            func_800C5590(VOICE(cue, W(cue, 0x6C)), F(cue, 0x8C) * F(cue, 0x7C) * F(cue, 0xDC + k * 4) * F(cue, 0xD8));
            func_800C57BC(VOICE(cue, W(cue, 0x6C)), F(cue, 0x170));
            W(cue, 0x6C) += 1;
        }
    }

random_mode:
    if (W(W(cue, 8), 0x8C) == 2 && W(W(cue, 0x24), 0x14) == 0 && W(W(cue, 0x24), 0x18) == 0) {
        uint32_t r = func_800BFEB8();
        uint32_t n = B(W(cue, 8), 0x97);
        sel = (r % n) & 0xFF;
        if (sel == B(cue, 0x28) && n != 1) sel = ((int32_t)(sel + 1) % (int32_t)n) & 0xFF;
        B(cue, 0x28) = (uint8_t)sel;
    }

after_pick:
    if (W(W(cue, 0x18), 0x2C) == 0) return 1;
    if (W(W(cue, 8), 0x8C) != 4) func_800BEDA4(cue);
    {
        uint32_t voice0 = W(cue, 0x2C);
        if (func_800C4220(voice0)) func_800BE838(cue);
    }

check_voices:
    grp = (uint8_t *)W(cue, 0x18);
    for (k = 0; k < W(grp, 0x6C); k = (k + 1) & 0xFF) {
        if (func_800C4220(W(W(cue, 0x18) + 0x2C, k * 4))) return 1;
        grp = (uint8_t *)W(cue, 0x18);
    }
    if (B(W(cue, 8), 0x97) == 0) {
        W(grp + 0x2C, k * 4) = 0;
        return 0;
    }
    if ((int32_t)W(grp, 0x1C) == -1 && W(grp, 0x6C) != 0) {
        W(grp, 0x2C) = 0;
        return 0;
    }
    if (W(cue, 0x70)) {
        int r = func_800BD8D0((uint8_t *)W(cue, 0x70));
        if (r) return 1;
        W(cue, 0x70) = 0;
    }
    switch (W(W(cue, 8), 0x8C)) {
    case 0:
        if (W(cue, 0x1C) == 0) goto pick_random;
        break;
    case 1:
        if (W(cue, 0x1C) < B(W(cue, 8), 0x97)) sel = B(cue, 0x1F);
        break;
    case 2:
    pick_random: {
            uint32_t r = func_800BFEB8();
            uint8_t *def = (uint8_t *)W(cue, 8);
            uint32_t n = B(def, 0x97);
            sel = (r % n) & 0xFF;
            if (sel == B(def, 0x9B) && n != 1) sel = ((int32_t)(sel + 1) % (int32_t)n) & 0xFF;
            B(W(cue, 8), 0x9B) = (uint8_t)sel;
        }
        break;
    case 3:
        sel = (W(cue, 0x1C) % B(W(cue, 8), 0x97)) & 0xFF;
        break;
    case 4:
        if (W(W(cue, 0x18), 0x1C) == 0) {
            sel = 0;
            W(cue, 0x6C) = 0;
        }
        break;
    }
    B(cue, 0x28) = (uint8_t)sel;
    if (sel == 0xFF) {
        W(W(cue, 0x18), 0x2C) = 0;
        return 0;
    }
    {
        uint8_t *def = (uint8_t *)W(cue, 8);
        W(cue, 0x1C) += 1;
        step = (uint8_t *)W(def, 0x7C) + sel * 0x24;
        W(cue, 0x24) = (uint32_t)step;
        if (W(def, 0x8C) == 4) {
            if (W(step, 0x18)) W(cue, 0x98) = func_800BED5C(W(W(def, 0x7C), 0x14), W(W(def, 0x7C), 0x18));
            else W(cue, 0x98) = 0;
            W(cue, 0x94) = W(cue, 0x98);
            for (k = 1; k < B(W(cue, 8), 0x97); k = (k + 1) & 0xFF) {
                uint8_t *e = (uint8_t *)W(W(cue, 8), 0x7C) + k * 0x24;
                int32_t hi = W(e, 0x18);
                if (hi) W(cue, 0x98 + k * 4) = func_800BED5C(W(e, 0x14), hi);
                else W(cue, 0x98 + k * 4) = hi;
                if ((int32_t)W(cue, 0x98 + k * 4) < (int32_t)W(cue, 0x94)) W(cue, 0x94) = W(cue, 0x98 + k * 4);
            }
            goto top;
        }
        if (W(step, 0x18)) W(cue, 0x94) = func_800BED5C(W(step, 0x14), W(step, 0x18));
        else W(cue, 0x94) = 0;
        goto top;
    }
}
}
