// Dolphin CARD CARDStat.c: UpdateIconOffsets (0x800A2118, func_800A2118).
#include <stdint.h>
extern "C" {

struct CARDStat {
    char fileName[32];            // +0x00
    uint32_t length;              // +0x20
    uint32_t time;                // +0x24
    uint8_t gameName[4];          // +0x28
    uint8_t company[2];           // +0x2C
    uint8_t bannerFormat;         // +0x2E
    uint8_t pad2F;
    uint32_t iconAddr;            // +0x30
    uint16_t iconFormat;          // +0x34
    uint16_t iconSpeed;           // +0x36
    uint32_t commentAddr;         // +0x38
    uint32_t offsetBanner;        // +0x3C
    uint32_t offsetBannerTlut;    // +0x40
    uint32_t offsetIcon[8];       // +0x44
    uint32_t offsetIconTlut;      // +0x64
    uint32_t offsetData;          // +0x68
};

void func_800A2118(uint8_t *ent, CARDStat *stat) {
    uint32_t offset;
    int iconTlut;
    int i;

    offset = *(uint32_t *)(ent + 0x2C);                    // ent->iconAddr
    if (offset == 0xFFFFFFFFu) {
        stat->bannerFormat = 0;
        stat->iconFormat = 0;
        stat->iconSpeed = 0;
        offset = 0;
    }

    iconTlut = 0;
    switch (ent[7] & 3) {                                  // CARDGetBannerFormat
    case 1:                                                // CARD_STAT_BANNER_C8
        stat->offsetBanner = offset;
        offset += 96 * 32;
        stat->offsetBannerTlut = offset;
        offset += 2 * 256;
        break;
    case 2:                                                // CARD_STAT_BANNER_RGB5A3
        stat->offsetBanner = offset;
        offset += 2 * 96 * 32;
        stat->offsetBannerTlut = 0xFFFFFFFFu;
        break;
    default:
        stat->offsetBanner = 0xFFFFFFFFu;
        stat->offsetBannerTlut = 0xFFFFFFFFu;
        break;
    }
    for (i = 0; i < 8; ++i) {
        switch ((*(uint16_t *)(ent + 0x30) >> (2 * i)) & 3) {   // CARDGetIconFormat
        case 1:                                            // CARD_STAT_ICON_C8
            stat->offsetIcon[i] = offset;
            offset += 32 * 32;
            iconTlut = 1;
            break;
        case 2:                                            // CARD_STAT_ICON_RGB5A3
            stat->offsetIcon[i] = offset;
            offset += 2 * 32 * 32;
            break;
        default:
            stat->offsetIcon[i] = 0xFFFFFFFFu;
            break;
        }
    }
    if (iconTlut) {
        stat->offsetIconTlut = offset;
        offset += 2 * 256;
    } else {
        stat->offsetIconTlut = 0xFFFFFFFFu;
    }
    stat->offsetData = offset;
}
}
