// Per-frame voice bookkeeping (0x800C2FB8, func_800C2FB8): advances the frame / second counters, frees voice handles not
// refreshed within the last two audio frames (compacting the handle list from its start, as the original does), and for
// each of the 64 voice slots detects a play-position wrap (loop or end) to fire the slot's end handlers.
#include <stdint.h>
extern "C" {

void func_800C4470(uint8_t *voice);     // free voice handle
void func_800C4E58(uint32_t slot);      // loop / end notification
void func_800C4CF0(uint32_t slot);      // release slot
void func_800C5264(void);               // commit voice parameters

#define W(p, off) (*(uint32_t *)((uint8_t *)(p) + (off)))
#define H(p, off) (*(uint16_t *)((uint8_t *)(p) + (off)))
#define SDA(off) (*(uint32_t *)(0x802613A0u - (off)))
#define gHandleList ((uint32_t *)0x8020901Cu)
#define gHandleCount SDA(0x7C10)
#define gAudioFrame SDA(0x7C50)
#define gSlots ((uint8_t *)0x8020741Cu)
#define gChannels 0x80204E20u

void func_800C2FB8(void) {
    uint32_t n, i, k;

    SDA(0x7C00) += 1;
    if (SDA(0x7C00) > 999) {
        SDA(0x7C00) = 0;
        SDA(0x7BFC) += 1;
    }
    n = gHandleCount;
    for (i = 0; i < gHandleCount; i++) {
        uint8_t *v = (uint8_t *)gHandleList[i];
        int32_t t, now;
        uint32_t cnt;
        if (!v) continue;
        t = W(v, 0x90);
        now = gAudioFrame;
        if (t == now || t + 1 == now || t + 2 == now) continue;
        func_800C4470(v);
        n--;
        cnt = gHandleCount;
        gHandleList[i] = 0;
        for (k = 0; k < cnt - 1; k++) gHandleList[k] = gHandleList[k + 1];
        gHandleList[gHandleCount - 1] = 0;
    }
    gHandleCount = n;

    for (k = 0; k <= 0x3F; k++) {
        uint8_t *e = gSlots + k * 0x64;
        uint8_t *h;
        uint32_t pos;
        if (W(e, 0x5C) == 0 || W(e, 0x48) == 0) continue;
        h = (uint8_t *)W(gChannels, W(e, 0) * 0x98);
        pos = h ? ((uint32_t)H(h, 0x1B2) << 16) + H(h, 0x1B4) : 0;
        if (pos < W(e, 0x4C)) {
            func_800C4E58(k);
            func_800C4CF0(k);
        }
        if (W(e, 0x5C)) W(e, 0x4C) = pos;
    }
    func_800C5264();
}
}
