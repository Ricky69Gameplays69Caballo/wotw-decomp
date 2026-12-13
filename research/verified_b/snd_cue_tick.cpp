// Per-frame cue update (0x800BE548, func_800BE548): publishes the frame tick count, runs the pause/resume fade
// (+0x84 length, +0x88 position, +0x90 direction, +0x80 paused) and the fade-out (+0x74 length, +0x78 remaining), then steps
// the sequencer (0x800BD8D0). Returns 1 when the cue has finished or faded out, 0 while it keeps running or is paused.
#include <stdint.h>
extern "C" {

void func_800BF4C4(const char *msg);       // warning
void func_800C3EE4(uint32_t voice);        // pause voice
void func_800C40A0(uint32_t voice);        // resume voice
void func_800BEAA8(uint8_t *cue);          // apply volume
void func_800C42A0(uint32_t voice);        // stop voice
int func_800BD8D0(uint8_t *cue);           // sequencer step
void func_800BE838(uint8_t *cue);          // stop cue

#define W(p, off) (*(uint32_t *)((uint8_t *)(p) + (off)))
#define B(p, off) (*(uint8_t *)((uint8_t *)(p) + (off)))
#define F(p, off) (*(float *)((uint8_t *)(p) + (off)))
#define gSoundActive (*(int32_t *)0x80259D6Cu)
#define gFrameTicks (*(int32_t *)0x80259D70u)

int func_800BE548(uint8_t *cue, int32_t ticks) {
    uint32_t k;
    int32_t pos;

    if (!cue) {
        func_800BF4C4((const char *)0x800F89DCu);
        return 0;
    }
    if (gSoundActive == 0) gSoundActive = 1;
    gFrameTicks = ticks;

    if ((int32_t)W(cue, 0x84) != -1) {
        if (W(cue, 0x90)) {
            pos = W(cue, 0x88);
            if (pos == 0) {
                for (k = 0; k < W(cue, 0x6C); k = (k + 1) & 0xFF) func_800C3EE4(W(cue, 0x2C + k * 4));
                W(cue, 0x84) = 0xFFFFFFFFu;
                W(cue, 0x80) = 1;
                return 0;
            }
            goto fade_down;
        }
        if (W(cue, 0x88) == 0) {
            for (k = 0; k < W(cue, 0x6C); k = (k + 1) & 0xFF) func_800C40A0(W(cue, 0x2C + k * 4));
            W(cue, 0x80) = 0;
        }
        pos = W(cue, 0x88);
        if (W(cue, 0x90)) goto fade_down;
        {
            int32_t len = W(cue, 0x84);
            W(cue, 0x88) = pos + gFrameTicks;
            if ((int32_t)W(cue, 0x88) > len) W(cue, 0x88) = len;
        }
        goto fade_apply;
    fade_down:
        W(cue, 0x88) = pos - gFrameTicks;
        if ((int32_t)W(cue, 0x88) < 0) W(cue, 0x88) = 0;
    fade_apply:
        if (W(cue, 0x84) != 0) F(cue, 0x8C) = (float)(int32_t)W(cue, 0x88) / (float)(int32_t)W(cue, 0x84);
        else F(cue, 0x8C) = *(float *)0x800F8A10u;
        func_800BEAA8(cue);
        if (W(cue, 0x90) == 0 && W(cue, 0x88) == W(cue, 0x84)) W(cue, 0x84) = 0xFFFFFFFFu;
    }

    if (W(cue, 0x80) != 0) return 0;
    if ((int32_t)W(cue, 0x74) != -1) {
        int32_t left = W(cue, 0x78);
        if (left == 0) {
            uint32_t n = B(W(cue, 8), 0x97);
            uint32_t cnt = n > 0xF ? 0x10 : n;
            for (k = 0; k < cnt; k = (k + 1) & 0xFF) func_800C42A0(W(cue, 0x2C + k * 4));
            return 1;
        }
        W(cue, 0x78) = left - gFrameTicks;
        if ((int32_t)W(cue, 0x78) < 0) W(cue, 0x78) = 0;
        F(cue, 0x7C) = (float)(int32_t)W(cue, 0x78) / (float)(int32_t)W(cue, 0x74);
        func_800BEAA8(cue);
    }
    if (func_800BD8D0(cue) == 0) return 1;
    func_800BE838(cue);
    return 0;
}
}
