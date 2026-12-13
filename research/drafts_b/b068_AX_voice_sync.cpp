// UNVERIFIED draft. Covers func_800CBDB4 (0x800CBDB4), func_800CBE48 (0x800CBE48), func_800CBE50 (0x800CBE50).
// func_800CBE50(voice) publishes a voice's changed parameter groups (bit mask at voice+0x1C) into the DSP parameter block of that voice
// (block table 0x80231D80 + index * 0xF4, index = voice+0x18); voice+0x138 is the voice's shadow copy of the block, voice+0x34 the ADPCM/loop data
// (voice+0x28 words, copied to 0x80231D80 + index*0x100 + 0x4D00).
#include "H_common.h"
extern "C" {

#define SD(off) U32(0x802613A0u + (off))

// func_800CBDB4(table = r3): add nine signed 16-bit deltas at table+0x52.. (step 2) to the ramp accumulators r13-0x7550.. (order is the original's, not sequential)
void func_800CBDB4(const int16_t *table_at_0x52 /* r3 base; reads r3+0x52..0x62 */) {
    const uint8_t *t = reinterpret_cast<const uint8_t *>(table_at_0x52);
    SD(-0x7550) += *reinterpret_cast<const int16_t *>(t + 0x52);
    SD(-0x7544) += *reinterpret_cast<const int16_t *>(t + 0x54);
    SD(-0x7538) += *reinterpret_cast<const int16_t *>(t + 0x56);
    SD(-0x754C) += *reinterpret_cast<const int16_t *>(t + 0x58);
    SD(-0x7540) += *reinterpret_cast<const int16_t *>(t + 0x5A);
    SD(-0x7534) += *reinterpret_cast<const int16_t *>(t + 0x5C);
    SD(-0x7548) += *reinterpret_cast<const int16_t *>(t + 0x5E);
    SD(-0x753C) += *reinterpret_cast<const int16_t *>(t + 0x60);
    SD(-0x7530) += *reinterpret_cast<const int16_t *>(t + 0x62);
}

uint32_t func_800CBE48(void) { return SD(-0x7520); }   // number of voice updates done this frame

static inline void cp16(uint8_t *d, const uint8_t *s, uint32_t off) { *reinterpret_cast<uint16_t *>(d + off) = *reinterpret_cast<const uint16_t *>(s + off); }
static inline void cp32(uint8_t *d, const uint8_t *s, uint32_t off) { *reinterpret_cast<uint32_t *>(d + off) = *reinterpret_cast<const uint32_t *>(s + off); }
static inline void copy_words(uint8_t *d, const uint8_t *s, uint32_t n) { for (uint32_t i = 0; i < n; ++i) cp32(d, s, i * 4); }

void func_800CBE50(uint8_t *voice) {
    SD(-0x7520) += 1;
    uint8_t *const pb  = reinterpret_cast<uint8_t *>(0x80231D80u) + U32(reinterpret_cast<uint32_t>(voice) + 0x18) * 0xF4;   // DSP-side parameter block
    uint8_t *const shd = voice + 0x138;                                                                                   // game-side shadow
    const uint32_t flags = U32(reinterpret_cast<uint32_t>(voice) + 0x1C);
    auto bit = [&](int b) { return (flags & (0x80000000u >> b)) != 0; };
    if (flags == 0) { cp16(shd, pb, 0x0E); cp16(shd, pb, 0x64); cp16(shd, pb, 0x7A); cp16(shd, pb, 0x7C); return; }   // nothing dirty: refresh play-state words
    if (bit(0)) {                                                                // full resync: copy the whole 0xD0-byte block, then the sample data
        for (uint32_t o = 0; o < 0xD0; o += 4) cp32(pb, shd, o);
        const uint32_t n = U32(reinterpret_cast<uint32_t>(voice) + 0x28);
        if (n != 0) {
            uint8_t *dst = reinterpret_cast<uint8_t *>(0x80231D80u) + U32(reinterpret_cast<uint32_t>(voice) + 0x18) * 0x100 + 0x4D00;
            copy_words(dst, voice + 0x34, n);
        }
        return;
    }
    // incremental updates; bit numbers are counted from the MSB of the 32-bit word (rlwinm mask begin/end operands)
    if (bit(31)) { cp16(pb, shd, 0x08); cp16(pb, shd, 0x0A); }                   // bit 0x00000001
    if (bit(30)) cp16(pb, shd, 0x0C);
    if (bit(29)) cp16(pb, shd, 0x0E); else cp16(shd, pb, 0x0E);                  // flag 0x4 pushes the new value, otherwise pull it back
    if (bit(28)) cp16(pb, shd, 0x10);
    if (bit(27)) for (uint32_t o = 0x12; o <= 0x34; o += 2) cp16(pb, shd, o);    // 19 halfwords of mixer coefficients
    if (bit(25)) { cp16(pb, shd, 0x40); cp16(pb, shd, 0x42); }
    else if (bit(26)) {
        for (uint32_t o = 0x36; o <= 0x42; o += 2) cp16(pb, shd, o);
        uint32_t *z = reinterpret_cast<uint32_t *>(U32(reinterpret_cast<uint32_t>(voice) + 0x134));   // clear the 16-word history buffer
        for (int i = 0; i < 16; ++i) z[i] = 0;
    }
    if (bit(24)) {                                                               // ADPCM coefficient set + loop info
        for (uint32_t o = 0x44; o <= 0x4C; o += 2) cp16(pb, shd, o);
        const uint32_t n = U32(reinterpret_cast<uint32_t>(voice) + 0x28);
        if (n != 0) {
            uint8_t *dst = reinterpret_cast<uint8_t *>(0x80231D80u) + U32(reinterpret_cast<uint32_t>(voice) + 0x18) * 0x100 + 0x4D00;
            copy_words(dst, voice + 0x34, n);
        }
    }
    if (bit(23)) for (uint32_t o = 0x52; o <= 0x62; o += 2) cp16(pb, shd, o);
    if (bit(21)) { cp16(shd, pb, 0x64); cp16(pb, shd, 0x66); }                   // bit 21: pull play position, push loop flag
    else if (bit(22)) { cp16(pb, shd, 0x64); cp16(pb, shd, 0x66); }
    if (bit(20)) { cp16(pb, shd, 0x68); cp16(pb, shd, 0x6A); cp16(pb, shd, 0x6C); }
    if (flags & 0x0001F000u) {                                                   // bits 15..18: sample-address group
        if (bit(18)) cp16(pb, shd, 0x6E);
        if (bit(17)) cp32(pb, shd, 0x72);
        if (bit(16)) cp32(pb, shd, 0x76);
        if (bit(15)) cp32(pb, shd, 0x7A); else cp32(shd, pb, 0x7A);
    } else if (bit(19)) { cp32(pb, shd, 0x6E); cp32(pb, shd, 0x72); cp32(pb, shd, 0x76); cp32(pb, shd, 0x7A); }
    else { cp16(shd, pb, 0x7A); cp16(shd, pb, 0x7C); }
    if (bit(14)) for (uint32_t o = 0x7E; o <= 0xA2; o += 4) cp32(pb, shd, o);    // ten unaligned words (filter coefficients)
    if (bit(12)) { cp16(pb, shd, 0xA6); cp16(pb, shd, 0xA8); }
    else if (bit(13)) { for (uint32_t o = 0xA6; o <= 0xAC; o += 2) cp16(pb, shd, o); /* continues up to 0xCC in the original (tail of the group is not traced) */ }
}
}
