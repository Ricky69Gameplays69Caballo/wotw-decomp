// Dolphin CARD CARDStat.c: CARDSetStatusAsync (0x800A2424).
#include <stdint.h>
extern "C" {

typedef void (*CARDCallback)(int32_t chan, int32_t result);

int32_t func_8009E3AC(int32_t chan, uint8_t **card);       // __CARDGetControlBlock
int32_t func_8009E464(uint8_t *card, int32_t result);      // __CARDPutControlBlock
uint8_t *func_8009EB20(uint8_t *card);                     // __CARDGetDirBlock
int32_t func_800A1018(uint8_t *card, uint8_t *ent);        // __CARDIsWritable
void func_800A2118(uint8_t *ent, uint8_t *stat);           // UpdateIconOffsets
int64_t func_8008E848(void);                               // OSGetTime
int64_t func_8007FF50(int64_t a, int64_t b);               // __div2i
int32_t func_8009ECC0(int32_t chan, CARDCallback cb);      // __CARDUpdateDir

#define W(p, off) (*(uint32_t *)((uint8_t *)(p) + (off)))
#define H(p, off) (*(uint16_t *)((uint8_t *)(p) + (off)))

int32_t CARDSetStatusAsync(int32_t chan, int32_t fileNo, uint8_t *stat, CARDCallback callback) {
    uint8_t *card;
    uint8_t *ent;
    int32_t result;

    if (fileNo < 0 || 127 <= fileNo ||
        (W(stat, 0x30) != 0xFFFFFFFFu && 0x200 <= W(stat, 0x30)) ||                 // iconAddr beyond CARD_READ_SIZE
        (W(stat, 0x38) != 0xFFFFFFFFu && 0x2000 - 0x40 < W(stat, 0x38) % 0x2000))   // comment straddles a block
        return -128;

    result = func_8009E3AC(chan, &card);
    if (result < 0) return result;

    ent = func_8009EB20(card) + fileNo * 0x40;
    result = func_800A1018(card, ent);
    if (result < 0) return func_8009E464(card, result);

    ent[7] = stat[0x2E];                                   // bannerFormat
    W(ent, 0x2C) = W(stat, 0x30);                          // iconAddr
    H(ent, 0x30) = H(stat, 0x34);                          // iconFormat
    H(ent, 0x32) = H(stat, 0x36);                          // iconSpeed
    W(ent, 0x3C) = W(stat, 0x38);                          // commentAddr
    func_800A2118(ent, stat);
    if (W(ent, 0x2C) == 0xFFFFFFFFu)
        H(ent, 0x32) = (uint16_t)((H(ent, 0x32) & ~3) | 1);   // CARDSetIconSpeed(ent, 0, CARD_STAT_SPEED_FAST)
    W(ent, 0x28) = (uint32_t)func_8007FF50(func_8008E848(), *(uint32_t *)0x800000F8u / 4);   // ent->time = OSTicksToSeconds(OSGetTime())

    result = func_8009ECC0(chan, callback);
    if (result < 0) func_8009E464(card, result);
    return result;
}
}
