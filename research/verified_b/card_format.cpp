// Dolphin CARD CARDFormat.c: __CARDFormatRegionAsync (0x800A087C, func_800A087C).
#include <stdint.h>
extern "C" {

typedef void (*CARDCallback)(int32_t chan, int32_t result);

int32_t func_8009E3AC(int32_t chan, uint8_t **card);            // __CARDGetControlBlock
void *func_80082874(void *dst, int c, uint32_t n);              // memset
uint8_t *func_8008C640(void);                                   // __OSLockSram
int func_8008CA34(int commit);                                  // __OSUnlockSram
int64_t func_8008E848(void);                                    // OSGetTime
uint8_t *func_8008C69C(void);                                   // __OSLockSramEx
int func_8008CA58(int commit);                                  // __OSUnlockSramEx
void func_8009ED84(void *ptr, int length, uint16_t *checksum, uint16_t *checksumInv);   // __CARDCheckSum
void func_80089D50(void *addr, uint32_t len);                   // DCStoreRange
int32_t func_8009E1E0(int32_t chan, uint32_t addr, void *cb);   // __CARDEraseSector
int32_t func_8009E464(uint8_t *card, int32_t result);           // __CARDPutControlBlock

#define W(p, off) (*(uint32_t *)((uint8_t *)(p) + (off)))
#define H(p, off) (*(uint16_t *)((uint8_t *)(p) + (off)))

int32_t func_800A087C(int32_t chan, uint32_t encode, CARDCallback callback) {
    uint8_t *card;
    uint8_t *id;
    uint8_t *dir;
    uint16_t *fat;
    int16_t i;
    int32_t result;
    uint8_t *sram;
    uint8_t *sramEx;
    uint16_t viDTVStatus;
    int64_t time;
    int64_t rand;

    result = func_8009E3AC(chan, &card);
    if (result < 0) return result;

    id = *(uint8_t **)(card + 0x80);                             // card->workArea
    func_80082874(id, 0xFF, 0x2000);
    viDTVStatus = *(volatile uint16_t *)0xCC00206Eu;             // __VIRegs[55]
    H(id, 0x24) = (uint16_t)encode;                              // id->encode

    sram = func_8008C640();
    W(id, 0x14) = W(sram, 0xC);                                  // counterBias
    W(id, 0x18) = sram[0x12];                                    // language
    func_8008CA34(0);

    rand = time = func_8008E848();

    sramEx = func_8008C69C();
    for (i = 0; i < 12; i++) {
        rand = (rand * 1103515245 + 12345) >> 16;
        id[i] = (uint8_t)(sramEx[chan * 12 + i] + rand);         // flashID[chan][i]
        rand = ((rand * 1103515245 + 12345) >> 16) & 0x7FFF;
    }
    func_8008CA58(0);

    W(id, 0x1C) = viDTVStatus;
    *(int64_t *)(id + 0xC) = time;

    H(id, 0x20) = 0;                                             // deviceID
    H(id, 0x22) = H(card, 8);                                    // size
    func_8009ED84(id, 0x1FC, (uint16_t *)(id + 0x1FC), (uint16_t *)(id + 0x1FE));

    for (i = 0; i < 2; i++) {
        dir = *(uint8_t **)(card + 0x80) + (1 + i) * 0x2000;
        func_80082874(dir, 0xFF, 0x2000);
        H(dir, 0x1FFA) = (uint16_t)i;                            // check->checkCode
        func_8009ED84(dir, 0x1FFC, (uint16_t *)(dir + 0x1FFC), (uint16_t *)(dir + 0x1FFE));
    }
    for (i = 0; i < 2; i++) {
        fat = (uint16_t *)(*(uint8_t **)(card + 0x80) + (3 + i) * 0x2000);
        func_80082874(fat, 0, 0x2000);
        fat[2] = (uint16_t)i;                                    // CARD_FAT_CHECKCODE
        fat[3] = (uint16_t)(H(card, 0x10) - 5);                  // CARD_FAT_FREEBLOCKS = cBlock - CARD_NUM_SYSTEM_BLOCK
        fat[4] = 4;                                              // CARD_FAT_LASTSLOT
        func_8009ED84(&fat[2], 0x1FFC, &fat[0], &fat[1]);
    }

    W(card, 0xD0) = (uint32_t)(callback ? (void *)callback : (void *)0x8009D480u);   // apiCallback / __CARDDefaultApiCallback
    func_80089D50(*(uint8_t **)(card + 0x80), 0xA000);

    W(card, 0x28) = 0;                                           // formatStep
    result = func_8009E1E0(chan, W(card, 0xC) * W(card, 0x28), (void *)0x800A0738u);   // FormatCallback
    if (result < 0) func_8009E464(card, result);
    return result;
}
}
