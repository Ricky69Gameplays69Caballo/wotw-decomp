// Dolphin AX AXVPB.c: per-voice PB sync (0x800CBE50, func_800CBE50). Copies the dirty parts of the voice's user-side PB
// (vpb + 0x138) into its DSP PB (0x80231D80 + index * 0xF4) according to the sync mask (vpb + 0x1C), reading back the state /
// current address the DSP owns when they were not written; AX_SYNC_ALL copies the whole PB. The ITD delay line (vpb + 0x34,
// count at vpb + 0x28) is exchanged with the voice's 256-byte slot at 0x80236A80.
#include <stdint.h>
extern "C" {

#define H(p, off) (*(uint16_t *)((uint8_t *)(p) + (off)))
#define W(p, off) (*(uint32_t *)((uint8_t *)(p) + (off)))
#define SDA(off) (*(uint32_t *)(0x802613A0u - (off)))
#define DSPPB 0x80231D80u

static inline void cph(uint8_t *d, const uint8_t *s, uint32_t from, uint32_t to) {
    for (uint32_t o = from; o <= to; o += 2) H(d, o) = H(s, o);
}

static inline void cpwords(uint32_t *d, const uint32_t *s, uint32_t n) {
    uint32_t k = n >> 3;
    while (k--) {
        d[0] = s[0]; d[1] = s[1]; d[2] = s[2]; d[3] = s[3];
        d[4] = s[4]; d[5] = s[5]; d[6] = s[6]; d[7] = s[7];
        d += 8;
        s += 8;
    }
    for (k = n & 7; k; k--) *d++ = *s++;
}

void func_800CBE50(uint8_t *vpb) {
    uint8_t *pb = vpb + 0x138;
    uint8_t *dsp = (uint8_t *)(DSPPB + W(vpb, 0x18) * 0xF4);
    uint32_t sync;

    SDA(0x7520) += 1;
    sync = W(vpb, 0x1C);
    if (sync == 0) {
        H(pb, 0xE) = H(dsp, 0xE);
        H(pb, 0x64) = H(dsp, 0x64);
        H(pb, 0x7A) = H(dsp, 0x7A);
        H(pb, 0x7C) = H(dsp, 0x7C);
        return;
    }
    if (sync & 0x80000000u) {
        uint32_t o;
        for (o = 0; o < 0xD0; o += 4) W(dsp, o) = W(pb, o);
        if (W(vpb, 0x28))
            cpwords((uint32_t *)(vpb + 0x34), (const uint32_t *)(DSPPB + W(vpb, 0x18) * 0x100 + 0x4D00), W(vpb, 0x28));
        return;
    }
    if (sync & 1) {
        H(dsp, 8) = H(pb, 8);
        H(dsp, 0xA) = H(pb, 0xA);
    }
    if (sync & 2) H(dsp, 0xC) = H(pb, 0xC);
    if (sync & 4) H(dsp, 0xE) = H(pb, 0xE);
    else H(pb, 0xE) = H(dsp, 0xE);
    if (sync & 8) H(dsp, 0x10) = H(pb, 0x10);
    if (sync & 0x10) cph(dsp, pb, 0x12, 0x34);
    if (sync & 0x40) {
        H(dsp, 0x40) = H(pb, 0x40);
        H(dsp, 0x42) = H(pb, 0x42);
    } else if (sync & 0x20) {
        uint32_t *z;
        int k;
        cph(dsp, pb, 0x36, 0x42);
        z = (uint32_t *)W(vpb, 0x134);
        for (k = 0; k < 16; k++) z[k] = 0;
    }
    if (sync & 0x80) {
        cph(dsp, pb, 0x44, 0x4C);
        if (W(vpb, 0x28))
            cpwords((uint32_t *)(DSPPB + W(vpb, 0x18) * 0x100 + 0x4D00), (const uint32_t *)(vpb + 0x34), W(vpb, 0x28));
    }
    if (sync & 0x100) cph(dsp, pb, 0x52, 0x62);
    if (sync & 0x400) {
        H(pb, 0x64) = H(dsp, 0x64);
        H(dsp, 0x66) = H(pb, 0x66);
    } else if (sync & 0x200) {
        H(dsp, 0x64) = H(pb, 0x64);
        H(dsp, 0x66) = H(pb, 0x66);
    }
    if (sync & 0x800) cph(dsp, pb, 0x68, 0x6C);
    if (sync & 0x1E000) {
        if (sync & 0x2000) H(dsp, 0x6E) = H(pb, 0x6E);
        if (sync & 0x4000) W(dsp, 0x72) = W(pb, 0x72);
        if (sync & 0x8000) W(dsp, 0x76) = W(pb, 0x76);
        if (sync & 0x10000) W(dsp, 0x7A) = W(pb, 0x7A);
        else W(pb, 0x7A) = W(dsp, 0x7A);
    } else if (sync & 0x1000) {
        W(dsp, 0x6E) = W(pb, 0x6E);
        W(dsp, 0x72) = W(pb, 0x72);
        W(dsp, 0x76) = W(pb, 0x76);
        W(dsp, 0x7A) = W(pb, 0x7A);
    } else {
        H(pb, 0x7A) = H(dsp, 0x7A);
        H(pb, 0x7C) = H(dsp, 0x7C);
    }
    if (sync & 0x20000) {
        uint32_t o;
        for (o = 0x7E; o <= 0xA2; o += 4) W(dsp, o) = W(pb, o);
    }
    if (sync & 0x80000) {
        H(dsp, 0xA6) = H(pb, 0xA6);
        H(dsp, 0xA8) = H(pb, 0xA8);
    } else if (sync & 0x40000) {
        cph(dsp, pb, 0xA6, 0xB2);
    }
    if (sync & 0x100000) cph(dsp, pb, 0xB4, 0xB8);
    if (sync & 0x400000) {
        H(dsp, 0xBE) = H(pb, 0xBE);
        H(dsp, 0xC0) = H(pb, 0xC0);
        return;
    }
    if (sync & 0x200000) cph(dsp, pb, 0xBA, 0xC0);
}
}
