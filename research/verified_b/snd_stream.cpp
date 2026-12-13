// Sound system init (0x800C0518, func_800C0518) and the per-frame audio callback it installs (0x800C05A0, func_800C05A0).
// The callback refills the streamed effect (mono or stereo double buffer, halves of 0x4000 samples) when its voice crosses
// a buffer half, stops it once the file end has been played, and does the same half-switch refill for the music stream.
#include <stdint.h>
extern "C" {

void func_8009B824(void *a, uint32_t b);
void func_8009B524(void);
void func_8009AE84(uint32_t a);
void func_800CA01C(void);
void func_800CDB90(void);
void func_800CFD24(void);
void func_800CDC5C(uint32_t stereo);
void func_8009AC54(uint32_t a);
void func_800D0764(float v);
void func_800D076C(float v);
void func_800CB93C(void *cb);
void func_800CFDB8(void);
uint32_t func_800C0BF0(uint32_t voice, uint32_t pos);   // which buffer half the voice plays
void func_800C6C5C(uint8_t *s, uint32_t dst);           // refill mono half
void func_800C53BC(uint32_t voice);                     // stop voice
void func_800C0D28(uint8_t *ch, uint32_t pos);          // set loop start
void func_800C0D58(uint8_t *ch, uint32_t pos);          // set loop end
void func_800C6CC0(uint8_t *s, uint32_t l, uint32_t r);   // refill stereo half
void func_800C03A8(const char *fmt, ...);               // report
void func_800C22B8(uint32_t voice, uint32_t pos);
void func_800C22E4(uint32_t voice, uint32_t pos);
void func_800C21D4(void);                               // refill music half
void func_800CECA8(void);

#define W(p, off) (*(uint32_t *)((uint8_t *)(p) + (off)))
#define H(p, off) (*(uint16_t *)((uint8_t *)(p) + (off)))
#define SDA(off) (0x802613A0u - (off))
#define gStream ((uint8_t *)0x8020921Cu)
#define gChannels 0x80204E1Cu
#define CH(i) ((uint8_t *)(gChannels + (i) * 0x98))
#define CHV(i) W(gChannels + 4, (i) * 0x98)
#define gMusic ((uint8_t *)0x80204970u)

void func_800C0518(void) {
    func_8009B824((void *)SDA(0x7628), 2);
    func_8009B524();
    func_8009AE84(0);
    func_800CA01C();
    func_800CDB90();
    func_800CFD24();
    if (W(SDA(0x7C80), 0) == 0) func_800CDC5C(0);
    else func_800CDC5C(1);
    func_8009AC54(0);
    func_800D0764(*(float *)0x800F8E40u);
    func_800D076C(*(float *)SDA(0x7C60));
    func_800CB93C((void *)0x800C05A0u);
}

static inline uint32_t blocksOf(uint32_t n) {
    return (uint32_t)((float)n / *(float *)0x800F8E80u);
}

void func_800C05A0(void) {
    uint8_t *e = gStream;

    if (!W(SDA(0x7C70), 0)) return;
    W(SDA(0x7C50), 0) += 1;
    func_800CFDB8();

    if (W(e, 0x80) != 0 && W(e, 4) != 0) {
        uint8_t *chans = (uint8_t *)W(e, 0);
        if (!chans) {
            W(e, 0x80) = 0;
        } else if (W(e, 0x90) == 0) {
            uint32_t idx = W(chans, 0);
            uint32_t half;
            if (CHV(idx)) {
                half = func_800C0BF0(CHV(idx), W(e, 0x60) * 2);
                if (half != W(e, 0x8C)) {
                    if (W(e, 0x74) == 0 && W(e, 0x7C) > 0x10000) W(e, 0x6C) = 1;
                    if (half == 1 && W(e, 0x7C) > 0x8000) func_800C6C5C(e, W(e, 0x5C));
                    if (W(e, 0xEC)) {
                        uint32_t i2 = W(W(e, 0), 0);
                        W(e, 0x80) = 0;
                        W(e, 0xEC) = 0;
                        func_800C53BC(W(CH(i2), 0));
                    }
                }
                W(e, 0x8C) = half;
                if (W(e, 0x74) != 0 && W(e, 0x98) == 0 && W(e, 0xA4) == half) {
                    uint32_t i3 = W(W(e, 0), 0);
                    uint32_t used = (W(e, 0x5C) + (W(e, 0x7C) - (blocksOf(W(e, 0x7C)) << 16))) * 2;
                    uint8_t *v = (uint8_t *)CHV(i3);
                    W(e, 0xEC) = 1;
                    if ((uint32_t)(H(v, 0x1B2) << 16) + H(v, 0x1B4) >= used) {
                        uint32_t i4 = W(W(e, 0), 0);
                        W(e, 0x80) = 0;
                        W(e, 0xEC) = 0;
                        func_800C53BC(W(CH(i4), 0));
                    }
                }
            }
        } else if (W(e, 0x90) == 1) {
            uint32_t idx = W(chans, 0);
            uint32_t half;
            if (CHV(idx)) {
                half = func_800C0BF0(CHV(idx), (W(e, 0x5C) + 0x4000) * 2);
                if (half != W(e, 0x8C)) {
                    uint32_t len = W(e, 0xE8) >> 1;
                    if (W(e, 0x74) == 0 && W(e, 0x7C) > 0x10000) W(e, 0x6C) = 1;
                    if (half == 0 && W(e, 0x98) && W(e, 0x7C) > 0x8000) {
                        uint8_t *ch = CH(W(W(e, 0), 0));
                        func_800C0D28(ch, W(e, 0x5C) + 0x4000);
                        func_800C0D58(ch, W(e, 0x5C) + len);
                        ch = CH(W(W(e, 0), 4));
                        func_800C0D28(ch, W(e, 0x60) + 0x4000);
                        func_800C0D58(ch, W(e, 0x60) + len);
                    }
                    if (half == 1 && W(e, 0x98) && W(e, 0x7C) > 0x8000) {
                        uint8_t *ch;
                        func_800C6CC0(e, W(e, 0x5C), W(e, 0x60));
                        ch = CH(W(W(e, 0), 0));
                        func_800C0D28(ch, W(e, 0x5C));
                        func_800C0D58(ch, W(e, 0x5C) + 0x4000 + len);
                        ch = CH(W(W(e, 0), 4));
                        func_800C0D28(ch, W(e, 0x60));
                        func_800C0D58(ch, W(e, 0x60) + 0x4000 + len);
                    }
                }
                W(e, 0x8C) = half;
                if (W(e, 0x74) != 0 && W(e, 0x98) == 0 && W(e, 0xA4) == half) {
                    uint32_t i3 = W(W(e, 0), 0);
                    uint32_t used = (W(e, 0x5C) + ((W(e, 0x7C) - (blocksOf(W(e, 0x7C)) << 16)) >> 1)) * 2;
                    uint8_t *v = (uint8_t *)CHV(i3);
                    if ((uint32_t)(H(v, 0x1B2) << 16) + H(v, 0x1B4) >= used) {
                        uint32_t i4 = W(W(e, 0), 0);
                        W(e, 0x80) = 0;
                        func_800C53BC(W(CH(i4), 0));
                    }
                }
            }
        } else {
            func_800C03A8((const char *)0x800F8E44u);
        }
    }

    if (W(gMusic, 0xC)) {
        uint32_t half = func_800C0BF0(W(W(gMusic, 0xB4), 4), (W(gMusic, 0xC4) + 0x4000) * 2);
        if (half != W(gMusic, 0xDC)) {
            uint32_t len = W(gMusic, 0xE4) >> 1;
            uint32_t cur = W(gMusic, 0xAC);
            if (W(gMusic, 0x1C) == 0) W(gMusic, 0xCC) = 1;
            if (half == 0) {
                func_800C22B8(W(W(gMusic, 0xB4), 4), W(gMusic, 0xC4) + 0x4000);
                func_800C22E4(W(W(gMusic, 0xB4), 4), W(gMusic, 0xC4) + len);
                func_800C22B8(W(W(gMusic, 0xB8), 4), W(gMusic, 0xC8) + 0x4000);
                func_800C22E4(W(W(gMusic, 0xB8), 4), W(gMusic, 0xC8) + len);
            }
            if (half == 1) {
                func_800C21D4();
                func_800C22B8(W(W(gMusic, 0xB4), 4), W(gMusic, 0xC4));
                func_800C22E4(W(W(gMusic, 0xB4), 4), W(gMusic, 0xC4) + 0x4000 + len);
                func_800C22B8(W(W(gMusic, 0xB8), 4), W(gMusic, 0xC8));
                func_800C22E4(W(W(gMusic, 0xB8), 4), W(gMusic, 0xC8) + 0x4000 + len);
            }
            if (W(gMusic, 0xE8) != cur) W(gMusic, 0xE8) = cur;
        }
        W(gMusic, 0xDC) = half;
    }
    func_800CECA8();
}
}
