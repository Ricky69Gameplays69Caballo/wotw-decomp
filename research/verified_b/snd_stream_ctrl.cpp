// Music stream controls (stream state 0x80204970, voices +0xB4 / +0xB8 with their hardware voice at +4; all need
// sound up, small-data 0x80259730). 0x800C1480 clamps the volume to 0..1 (NaN passes through), converts it (0x800C0E60)
// and applies it to both voices (0x800C5A8C). 0x800C152C pauses once (+0x24): if a stream runs (0x80259760) it
// remembers whether it was already paused (+0x10 -> +0x20) and mutes both voices (0x800CCB28(v, 0)); 0x800C15E8
// resumes once, unmuting them unless the stream had been paused before.
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define F(a) (*(volatile float *)(uint32_t)(a))
#define STATE 0x80204970u
#define SOUND_UP W(0x80259730u)
#define RUNNING W(0x80259760u)

extern "C" {
void func_800C03A8(const char *fmt, ...);                       // debug print
uint32_t func_800C0E60(float volume);
void func_800C5A8C(uint32_t voice, uint32_t volume);
void func_800CCB28(uint32_t hw, int on);
}

static inline void set_voices(int on) {
    uint32_t a = W(STATE + 0xB4);
    if (a != 0 && W(a + 4) != 0)
        func_800CCB28(W(a + 4), on);
    uint32_t b = W(STATE + 0xB8);
    if (b != 0 && W(b + 4) != 0)
        func_800CCB28(W(b + 4), on);
}

extern "C" void func_800C1480(float volume) {
    if (SOUND_UP == 0)
        return;
    func_800C03A8((const char *)0x800F92A0u);
    float hi = F(0x800F92C0u);
    if (volume > hi) {
        volume = hi;
    } else {
        float lo = F(0x800F92C4u);
        if (volume < lo)
            volume = lo;
    }
    uint32_t v = func_800C0E60(volume);
    if (W(STATE + 0xB4) != 0)
        func_800C5A8C(W(STATE + 0xB4), v);
    if (W(STATE + 0xB8) != 0)
        func_800C5A8C(W(STATE + 0xB8), v);
}

extern "C" void func_800C152C(void) {
    if (SOUND_UP == 0 || W(STATE + 0x24) != 0)
        return;
    uint32_t running = RUNNING;
    W(STATE + 0x24) = 1;
    if (running == 0)
        return;
    func_800C03A8((const char *)0x800F92C8u);
    if (W(STATE + 0x10) != 0)
        W(STATE + 0x20) = 1;
    set_voices(0);
}

extern "C" void func_800C15E8(void) {
    if (SOUND_UP == 0 || W(STATE + 0x24) == 0)
        return;
    uint32_t running = RUNNING;
    W(STATE + 0x24) = 0;
    if (running == 0)
        return;
    func_800C03A8((const char *)0x800F92E4u);
    if (W(STATE + 0x20) != 0)
        return;
    set_voices(1);
}
