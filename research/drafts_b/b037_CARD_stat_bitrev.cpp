// UNVERIFIED draft. func_800A2118 = UpdateIconOffsets (0x800A2118, 504 B), CARDSetStatusAsync (0x800A2424, 372 B), bitrev (0x800A265C, 364 B).
#include "H_common.h"
extern "C" {

struct CARDStat {                     // offsets used by the code (stat pointer in r4 / r29)
    uint8_t  bannerFormat;            // +0x2E
    uint32_t iconAddr;                // +0x30
    uint16_t iconFormat;              // +0x34  (2 bits per icon)
    uint16_t iconSpeed;               // +0x36
    uint32_t commentAddr;             // +0x38
    uint32_t offsetBanner;            // +0x3C
    uint32_t offsetBannerTlut;        // +0x40
    uint32_t offsetIcon[8];           // +0x44
    uint32_t offsetIconTlut;          // +0x64
    uint32_t offsetData;              // +0x68
};
// directory entry fields: +0x07 bannerFormat, +0x2C iconAddr, +0x30 iconFormat, +0x32 iconSpeed, +0x3C commentAddr

// ---- UpdateIconOffsets(dirEntry = r3, stat = r4): computes the byte offsets of banner, icons, palette and data inside the file image
//   banner : format 1 (C8: 0xC00 bytes pixels + 0x200 palette) or 2 (RGB5A3: 0x1800) ; none otherwise (offsets = -1)
//   icons  : for each of the 8 icons, format 1 (C8, 0x400 bytes, shares one 0x200 byte palette) or 2 (RGB5A3, 0x800 bytes) or none (offset -1)
void UpdateIconOffsets(const uint8_t *dir_entry, CARDStat *stat) {
    uint32_t offset = *reinterpret_cast<const uint32_t *>(dir_entry + 0x2C);                         // iconAddr
    if (offset == 0xFFFFFFFFu) {                                                                       // no icon data at all
        stat->bannerFormat = 0; stat->iconFormat = 0; stat->iconSpeed = 0; offset = 0;
    }
    bool have_palette_icon = false;
    switch (dir_entry[7] & 3u) {                                                                       // banner format
    case 1: stat->offsetBanner = offset; stat->offsetBannerTlut = offset + 0xC00; offset += 0xE00; break;
    case 2: stat->offsetBanner = offset; stat->offsetBannerTlut = 0xFFFFFFFFu;    offset += 0x1800; break;
    default: stat->offsetBanner = 0xFFFFFFFFu; stat->offsetBannerTlut = 0xFFFFFFFFu; break;
    }
    const uint16_t formats = *reinterpret_cast<const uint16_t *>(dir_entry + 0x30);
    for (unsigned i = 0; i < 8; ++i) {                                                                 // 8 icons x 2 bits (loop unrolled 4x in the original)
        switch ((formats >> (2 * i)) & 3u) {
        case 1: stat->offsetIcon[i] = offset; have_palette_icon = true; offset += 0x400; break;
        case 2: stat->offsetIcon[i] = offset; offset += 0x800; break;
        default: stat->offsetIcon[i] = 0xFFFFFFFFu; break;
        }
    }
    if (have_palette_icon) { stat->offsetIconTlut = offset; offset += 0x200; }
    else                   stat->offsetIconTlut = 0xFFFFFFFFu;
    stat->offsetData = offset;
}

// ---- CARDSetStatusAsync(chan = r3, fileNo = r4, stat = r5, callback = r6)
//  validates fileNo (0..126), stat->iconAddr (-1 or < 0x200) and stat->commentAddr (-1 or an offset with low 13 bits <= 0x1FC0): -128 otherwise;
//  copies banner format, icon address/format/speed and comment address into the directory entry, recomputes the offsets, stamps the modification
//  time (OSGetTime() / (busClock/4)) and writes the directory back with __CARDUpdateDir (0x8009ECC0).
int32_t CARDSetStatusAsync(int32_t chan, int32_t file_no, CARDStat *stat, void (*callback)(int32_t, int32_t)) {
    if (file_no < 0 || file_no >= 0x7F) return -0x80;
    if (stat->iconAddr != 0xFFFFFFFFu && stat->iconAddr >= 0x200) return -0x80;
    if (stat->commentAddr != 0xFFFFFFFFu && (stat->commentAddr & 0x1FFF) > 0x1FC0) return -0x80;
    uint32_t card;
    int32_t r = reinterpret_cast<int32_t (*)(int32_t, uint32_t *)>(0x8009E3ACu)(chan, &card);
    if (r < 0) return r;
    uint8_t *entry = reinterpret_cast<uint8_t *>(reinterpret_cast<uint32_t (*)(void)>(0x8009EB20u)() + (static_cast<uint32_t>(file_no) << 6));
    r = reinterpret_cast<int32_t (*)(uint32_t, uint8_t *)>(0x800A1018u)(card, entry);                 // permission check
    if (r < 0) { reinterpret_cast<void (*)(uint32_t, int32_t)>(0x8009E464u)(card, r); return r; }
    entry[7] = stat->bannerFormat;
    *reinterpret_cast<uint32_t *>(entry + 0x2C) = stat->iconAddr;
    *reinterpret_cast<uint16_t *>(entry + 0x30) = stat->iconFormat;
    *reinterpret_cast<uint16_t *>(entry + 0x32) = stat->iconSpeed;
    *reinterpret_cast<uint32_t *>(entry + 0x3C) = stat->commentAddr;
    UpdateIconOffsets(entry, stat);
    if (*reinterpret_cast<uint32_t *>(entry + 0x2C) == 0xFFFFFFFFu)                                    // no icon: force "icon speed" low bits to format 1
        *reinterpret_cast<uint16_t *>(entry + 0x32) = static_cast<uint16_t>((*reinterpret_cast<uint16_t *>(entry + 0x32) & 0xFFFC) | 1);
    const uint32_t ticks_per_second = U32(0x800000F8u) >> 2;
    const int64_t now = reinterpret_cast<int64_t (*)(void)>(0x8008E848u)();
    *reinterpret_cast<uint32_t *>(entry + 0x28) = static_cast<uint32_t>(reinterpret_cast<int64_t (*)(int64_t, int64_t)>(0x8007FF50u)(now, ticks_per_second));   // dir->time (seconds)
    r = reinterpret_cast<int32_t (*)(int32_t, void (*)(int32_t, int32_t))>(0x8009ECC0u)(chan, callback);   // __CARDUpdateDir
    if (r < 0) reinterpret_cast<void (*)(uint32_t, int32_t)>(0x8009E464u)(card, r);
    return r;
}

// ---- bitrev(x): bit permutation used by the card unlock cipher.  Bits 0..15 of x go to bits 31..16 (reversed order); bits 16..30 go
// to bits 14,12,...  (shifted right by an increasing odd step: j = 1,3,5,...); bit 31 is copied to bit 0 (r6 = x >> 31 ORed in once).
uint32_t bitrev(uint32_t x) {
    uint32_t out = 0;
    const uint32_t top = x >> 31;                                    // r6
    unsigned low_count = 0;                                          // r9 : number of low bits already placed
    unsigned shift = 1;                                              // r10 : right shift for the upper half (starts at 1, +2 each time)
    for (unsigned i = 0; i < 32; ++i) {
        if (i > 15) {
            if (i == 31) out |= top;
            else { out |= (x & (1u << i)) >> shift; shift += 2; }
        } else {
            out |= (x & (1u << i)) << (31 - i - low_count);          // bit i -> position 31 - i - low_count
            ++low_count;
        }
    }
    return out;
}
}
