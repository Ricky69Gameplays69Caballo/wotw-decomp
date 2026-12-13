// Start a sample of a sound bank (0x800C316C, func_800C316C). Takes a free voice slot (0x8020741C, 64 x 0x64; stealing one
// through 0x800C4FBC when full), then plays the sample either streamed from disc (mono or stereo double-buffer stream,
// 0x8020921C) or from ARAM (one or two hardware channels, 0x80204E1C), configures rate / loop / mix, starts the channels and
// registers a voice handle. Returns the handle, or -1.
#include <stdint.h>
extern "C" {

void func_800C03A8(const char *fmt, ...);
void func_800C0460(const char *fmt, ...);
void func_8008254C(const char *fmt, ...);
int32_t func_800C4FBC(uint32_t a);                     // steal a voice slot
int func_800C43D4(void);                               // streaming busy
int32_t func_800C5108(uint32_t owner);                 // stop owner's stream
void func_800C5480(uint8_t *slot);                     // free voice slot
int32_t func_800C6274(uint32_t file, uint32_t off, uint32_t len);   // open stream
int32_t func_800C4790(uint8_t *smp, uint32_t owner, uint32_t start, uint32_t end);   // allocate streamed channel
void func_800C6C00(uint8_t *stream);                   // free stream
void func_800C52F8(uint32_t voice, uint32_t streamed, uint32_t loop);
void func_800C4B64(uint8_t *ch, uint32_t rate, uint32_t loop, uint32_t mono);
void func_800C5A54(uint8_t *ch, float a, float b, float c, float d);   // mix
int32_t func_800C45F0(uint8_t *smp, uint32_t addr, uint32_t owner);   // allocate ARAM channel
void func_800C4414(uint8_t *ch);                       // start channel
void func_800C4F84(uint32_t voice, int32_t pos);       // set loop point
uint32_t func_800C4C70(void);                          // new handle
void *func_80082874(void *dst, int c, uint32_t n);     // memset

#define W(p, off) (*(uint32_t *)((uint8_t *)(p) + (off)))
#define H(p, off) (*(uint16_t *)((uint8_t *)(p) + (off)))
#define F(p, off) (*(float *)((uint8_t *)(p) + (off)))
#define SDA(off) (*(uint32_t *)(0x802613A0u - (off)))
#define K(a) (*(float *)(a))
#define SLOTS ((uint8_t *)0x8020741Cu)
#define STREAMS ((uint8_t *)0x8020921Cu)
#define CH(i) ((uint8_t *)(0x80204E1Cu + (i) * 0x98))
#define CHUSED ((uint32_t *)0x80208D1Cu)
#define HANDLES ((uint32_t *)0x80208E1Cu)
#define FILES ((uint32_t *)0x80204A60u)

static inline uint32_t rateWord(uint32_t len, float rate) {
    return (uint32_t)((float)len / (rate * K(0x800F9768u)));
}

int32_t func_800C316C(uint8_t *bank, uint32_t sid, uint32_t owner) {
    uint32_t slot = 0x41;
    uint32_t loop = 1;
    uint8_t *s = (uint8_t *)W(bank, 0x38) + sid * 0xF4;
    uint8_t *v;
    uint32_t k;
    int32_t ch, ch2;
    uint32_t h;

    if (!SDA(0x7C70)) return -1;
    func_800C03A8((const char *)0x800F95C8u);
    if (W(s, 4)) func_800C0460((const char *)0x800F95E0u, sid);
    if (W(SLOTS, 0x5C) == 0) {
        W(SLOTS, 0x5C) = 1;
        slot = 0;
    } else {
        for (k = 1; k <= 0x3F; k++) {
            if (W(SLOTS + k * 0x64, 0x5C) == 0) {
                slot = k;
                W(SLOTS + k * 0x64, 0x5C) = 1;
                break;
            }
        }
    }
    if (slot > 0x40) {
        int32_t r = func_800C4FBC(0);
        if (r == -1) return -1;
        slot = r;
        W(SLOTS + slot * 0x64, 0x5C) = 1;
        func_800C03A8((const char *)0x800F9614u, slot);
    }
    v = SLOTS + slot * 0x64;
    if (W(s, 4) && func_800C43D4() == 1 && func_800C5108(owner) == -1) goto fail_slot;

    W(v, 0x50) = (W(s, 0xC) & 4) ? 1 : 0;
    W(v, 0x2C) = 1;
    func_800C0460((const char *)0x800F9638u, W(s, 4));
    func_800C0460((const char *)0x800F964Cu, W(s, 0));
    func_800C0460((const char *)0x800F9664u, W(s, 8));
    func_800C0460((const char *)0x800F9678u, W(s, 0x2C));
    func_800C0460((const char *)0x800F968Cu, W(s, 0x18) - W(s, 0x14));
    W(v, 0x38) = owner;
    W(v, 0x3C) = owner;
    W(v, 0x48) = (W(s, 4) == 0 && W(s, 8) == 0) ? 1 : 0;
    W(v, 0x54) = W(s, 8);
    W(v, 0x60) = W(s, 4);

    if (W(s, 4)) {
        uint32_t file;
        uint8_t *st;
        float rate;
        uint32_t len, a, end;
        int32_t si;
        for (k = 0; k <= 0x1F; k++) {
            if (FILES[k * 2] == (uint32_t)bank) {
                file = FILES[k * 2 + 1];
                break;
            }
        }
        if (W(s, 0) != 0 || (W(s, 0xC) & 0x40)) {
            rate = (float)W(s, 0x2C);
            len = W(s, 0x18) - W(s, 0x14);
            si = func_800C6274(file, W(s, 0x14), len);
            if (si < 0) {
                func_800C0460((const char *)0x800F96A0u);
                goto fail_slot;
            }
            st = STREAMS + si * 0xF0;
            W(st, 0x90) = 1;
            W(st, 0x6C) = 2;
            W(st, 0) = (uint32_t)v;
            W(st, 0xA0) = 0;
            W(st, 0x98) = W(s, 8);
            a = W(st, 0x5C);
            end = (W(s, 8) && W(st, 0x7C) <= 0x10000) ? a + (W(st, 0x7C) >> 1) - 1 : a + 0x7FFF;
            ch = func_800C4790(s + 0x14, owner, a, end);
            if (ch < 0) goto fail_both;
            W(CH(ch), 0) = slot;
            W(CH(ch), 0x84) = rateWord(len, rate);
            CHUSED[ch] = 1;
            W(v, 0) = ch;
            func_800C52F8(W(CH(ch), 4), 1, W(s, 8));
            if (W(s, 0xC) & 8) loop = 0;
            func_800C4B64(CH(ch), W(s, 0x2C), loop, W(v, 0x50));
            func_800C5A54(CH(ch), K(0x800F9778u), K(0x800F977Cu), K(0x800F9778u), K(0x800F9780u));
            a = W(st, 0x60);
            end = (W(s, 8) && W(st, 0x7C) <= 0x10000) ? a + (W(st, 0x7C) >> 1) - 1 : a + 0x7FFF;
            ch2 = func_800C4790(s + 0x84, owner, a, end);
            if (ch2 < 0) goto fail_both;
            W(v, 4) = ch2;
            CHUSED[ch2] = 1;
            W(CH(ch2), 0) = slot;
            func_800C52F8(W(CH(ch2), 4), 1, W(s, 8));
            if (W(s, 0xC) & 8) loop = 0;
            func_800C4B64(CH(ch2), W(s, 0x9C), loop, W(v, 0x50));
            func_800C5A54(CH(ch2), K(0x800F9778u), K(0x800F977Cu), K(0x800F9778u), K(0x800F9784u));
            F(v, 8) = K(0x800F977Cu);
            F(v, 0xC) = K(0x800F9788u);
            F(v, 0x10) = F(s, 0x10);
            F(v, 0x44) = K(0x800F9778u);
            F(v, 0x34) = K(0x800F9778u);
            F(v, 0x30) = K(0x800F9778u);
            func_80082874(v + 0x14, 0, 0xC);
            func_80082874(v + 0x20, 0, 0xC);
            goto tail;
        } else {
            rate = (float)W(s, 0x2C);
            len = W(s, 0x18) - W(s, 0x14);
            si = func_800C6274(file, W(s, 0x14), len);
            if (si < 0) {
                func_8008254C((const char *)0x800F96F8u);
                goto fail_slot;
            }
            st = STREAMS + si * 0xF0;
            W(st, 0x90) = 0;
            W(st, 0x6C) = 2;
            W(st, 0) = (uint32_t)v;
            W(st, 0x98) = W(s, 8);
            W(st, 0xA0) = (W(s, 8) && len > 0x10000) ? 1 : 0;
            a = W(st, 0x5C);
            if (W(s, 8) && W(st, 0x7C) <= 0x10000) end = a + W(st, 0x7C) - 1;
            else end = a + 0x10000 - 1;
            ch = func_800C4790(s + 0x14, owner, a, end);
            if (ch < 0) {
                func_8008254C((const char *)0x800F9720u, owner);
                goto fail_both;
            }
            W(CH(ch), 0x84) = rateWord(len, rate);
            W(CH(ch), 0) = slot;
            CHUSED[ch] = 1;
            W(v, 0) = ch;
            func_800C52F8(W(CH(ch), 4), 1, W(s, 8));
            if (W(s, 0xC) & 8) loop = 0;
            func_800C4B64(CH(ch), W(s, 0x2C), loop, W(v, 0x50));
            W(v, 4) = 0xFFFFFFFFu;
            F(v, 8) = K(0x800F977Cu);
            F(v, 0xC) = K(0x800F9788u);
            F(v, 0x10) = F(s, 0x10);
            F(v, 0x44) = K(0x800F9778u);
            F(v, 0x34) = K(0x800F9778u);
            F(v, 0x30) = K(0x800F9778u);
            func_80082874(v + 0x14, 0, 0xC);
            func_80082874(v + 0x20, 0, 0xC);
            goto tail;
        }
    fail_both:
        func_800C5480(v);
        func_800C6C00(st);
        return -1;
    } else {
        float rate;
        uint32_t len;
        int stereo;
        ch = func_800C45F0(s + 0x14, W(bank, 4) + W(s, 0x14), owner);
        if (ch < 0) goto fail_slot;
        W(CH(ch), 0) = slot;
        rate = (float)W(s, 0x2C);
        len = W(s, 0x18) - W(s, 0x14);
        W(CH(ch), 0x84) = rateWord(len, rate);
        CHUSED[ch] = 1;
        W(v, 0) = ch;
        func_800C52F8(W(CH(ch), 4), 0, W(s, 8));
        if (W(s, 0xC) & 8) loop = 0;
        stereo = W(s, 0) != 0 || (W(s, 0xC) & 0x40);
        func_800C4B64(CH(ch), W(s, 0x2C), loop, W(v, 0x50));
        if (stereo) func_800C5A54(CH(ch), K(0x800F9778u), K(0x800F977Cu), K(0x800F9778u), K(0x800F9780u));
        if (W(s, 0) != 0 || (W(s, 0xC) & 0x40)) {
            ch2 = func_800C45F0(s + 0x84, W(bank, 4) + W(s, 0x84), owner);
            if (ch2 < 0) goto fail_slot;
            CHUSED[ch2] = 1;
            W(CH(ch2), 0) = slot;
            func_800C52F8(W(CH(ch2), 4), 0, W(s, 8));
            func_800C4B64(CH(ch2), W(s, 0x9C), loop, W(v, 0x50));
            func_800C5A54(CH(ch2), K(0x800F9778u), K(0x800F977Cu), K(0x800F9778u), K(0x800F9784u));
        } else {
            ch2 = -1;
        }
        F(v, 8) = K(0x800F977Cu);
        F(v, 0xC) = K(0x800F9788u);
        W(v, 4) = ch2;
        F(v, 0x10) = F(s, 0x10);
        F(v, 0x44) = K(0x800F9778u);
        F(v, 0x34) = K(0x800F9778u);
        F(v, 0x30) = K(0x800F9778u);
        func_80082874(v + 0x14, 0, 0xC);
        func_80082874(v + 0x20, 0, 0xC);
        {
            uint32_t c0 = W(v, 0);
            func_800C4414(CH(c0));
            CHUSED[c0] = 2;
            if (W(s, 8)) {
                uint8_t *hv = (uint8_t *)W(CH(c0), 4);
                func_800C4F84((uint32_t)hv, (int32_t)(((uint32_t)H(hv, 0x1AA) << 16) + H(hv, 0x1AC)) / 2);
            }
        }
        if (W(s, 0) != 0 || (W(s, 0xC) & 0x40)) {
            uint32_t c1 = W(v, 4);
            func_800C4414(CH(c1));
            CHUSED[c1] = 2;
            if (W(s, 8)) {
                uint8_t *hv = (uint8_t *)W(CH(c1), 4);
                func_800C4F84((uint32_t)hv, (int32_t)(((uint32_t)H(hv, 0x1AA) << 16) + H(hv, 0x1AC)) / 2);
            }
        }
    }

tail:
    W(v, 0x40) = 1;
    h = func_800C4C70();
    for (k = 0; k <= 0x3F; k++) {
        if ((int32_t)HANDLES[k * 2 + 1] < 0) {
            HANDLES[k * 2] = slot;
            HANDLES[k * 2 + 1] = h;
            break;
        }
    }
    if (!h) func_800C03A8((const char *)0x800F9744u);
    return h;

fail_slot:
    func_800C5480(v);
    return -1;
}
}
