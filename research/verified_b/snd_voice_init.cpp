// Voice system init (0x800C4928, func_800C4928): clears the 64 channels and 64 voice slots, allocates one AX voice per channel
// (the two music channels at top priority) with the drop callback 0x800C4AAC, clears the handle list and reserves the music
// channels. func_800C4AAC is that callback: it reports and stops the slot that lost its voice.
#include <stdint.h>
extern "C" {

void func_800C51CC(uint8_t *ch, uint32_t a);                     // reset channel
void func_800C5480(uint8_t *slot);                               // free voice slot
uint32_t func_800CA394(uint32_t prio, void *cb, uint32_t user);  // AXAcquireVoice
void func_8008254C(const char *fmt, ...);                        // OSReport
void func_800C53BC(uint32_t slot);                               // stop slot

#define W(p, off) (*(uint32_t *)((uint8_t *)(p) + (off)))
#define SDA(off) (*(uint32_t *)(0x802613A0u - (off)))
#define SLOTS ((uint8_t *)0x8020741Cu)
#define CHBASE ((uint8_t *)0x80204E1Cu)
#define CH(i) (CHBASE + (i) * 0x98)
#define CHUSED ((uint32_t *)0x80208D1Cu)
#define HANDLES ((uint32_t *)0x80208E1Cu)
#define HLIST ((uint32_t *)0x8020901Cu)

int func_800C4928(void) {
    uint8_t *c = CHBASE;
    uint32_t *u;
    uint8_t *s;
    uint32_t *hp;
    uint32_t k;

    for (u = CHUSED; u <= CHUSED + 0x3F; u++) {
        W(c, 0x94) = 0;
        func_800C51CC(c, 0);
        c += 0x98;
        *u = 0;
    }
    hp = HANDLES + 1;
    for (s = SLOTS; s <= SLOTS + 0x189C; s += 0x64) {
        W(s, 0x5C) = 0;
        *hp = 0xFFFFFFFFu;
        func_800C5480(s);
        hp += 2;
    }
    SDA(0x7C0C) = 0x64;
    for (k = 0; k <= 0x3F; k++) {
        uint32_t prio = (k == SDA(0x7C08) || k == SDA(0x7C04)) ? 0x1F : 1;
        W(CH(k), 4) = func_800CA394(prio, (void *)0x800C4AACu, k);
        W(CH(k), 0x88) = 0;
    }
    for (k = 0; k < 0x80; k++) HLIST[k] = 0;
    {
        uint32_t a = SDA(0x7C08), b = SDA(0x7C04);
        W(CH(a), 0x88) = 1;
        W(CH(a), 0x94) = 1;
        W(CH(b), 0x88) = 1;
        SDA(0x7C50) = 0;
        W(CH(b), 0x94) = 1;
        SDA(0x7C10) = 0;
    }
    return 1;
}

void func_800C4AAC(uint8_t *vpb) {
    uint32_t idx = W(vpb, 0x14);
    uint32_t slot = W(CH(idx), 0);
    func_8008254C((const char *)0x800F97F0u, slot, idx);
    func_800C53BC(slot);
    W(CH(idx), 0x88) = 2;
}
}
