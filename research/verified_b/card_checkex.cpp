// Dolphin CARD CARDCheck.c: CARDCheckExAsync (0x8009F708, func_8009F708).
#include <stdint.h>
extern "C" {

typedef void (*CARDCallback)(int32_t chan, int32_t result);

int32_t func_8009E3AC(int32_t chan, uint8_t **card);                  // __CARDGetControlBlock
int32_t func_8009E464(uint8_t *card, int32_t result);                 // __CARDPutControlBlock
int32_t func_8009EF34(uint8_t *card);                                 // VerifyID
int32_t func_8009F1B8(uint8_t *card, int *current);                   // VerifyDir
int32_t func_8009F3F8(uint8_t *card, int *current);                   // VerifyFAT
int32_t func_8009ECC0(int32_t chan, CARDCallback cb);                 // __CARDUpdateDir
int32_t func_8009EA74(int32_t chan, uint16_t *fat, CARDCallback cb);  // __CARDUpdateFatBlock
void *func_800827D0(void *dst, const void *src, uint32_t n);         // memcpy
void *func_80082874(void *dst, int v, uint32_t n);                   // memset
int func_8008B060(void);                                              // OSDisableInterrupts
int func_8008B088(int);                                               // OSRestoreInterrupts

#define WORKAREA(card) (*(uint8_t **)((card) + 0x80))
#define CURRENTDIR(card) (*(uint8_t **)((card) + 0x84))
#define CURRENTFAT(card) (*(uint16_t **)((card) + 0x88))
#define CBLOCK(card) (*(uint16_t *)((card) + 0x10))

int32_t func_8009F708(int32_t chan, int32_t *xferBytes, CARDCallback callback) {
    uint8_t *card;
    uint8_t *dir[2];
    uint16_t *fat[2];
    uint16_t *map;
    int32_t result;
    int errors;
    int currentFat;
    int currentDir;
    int32_t fileNo;
    uint16_t iBlock;
    uint16_t cBlock;
    uint16_t cFree;
    int updateFat = 0;
    int updateDir = 0;
    int updateOrphan = 0;

    if (xferBytes) *xferBytes = 0;
    result = func_8009E3AC(chan, &card);
    if (result < 0) return result;
    result = func_8009EF34(card);
    if (result < 0) return func_8009E464(card, result);
    errors = func_8009F1B8(card, &currentDir);
    errors += func_8009F3F8(card, &currentFat);
    if (1 < errors) return func_8009E464(card, -6);

    dir[0] = WORKAREA(card) + 0x2000;
    dir[1] = WORKAREA(card) + 0x4000;
    fat[0] = (uint16_t *)(WORKAREA(card) + 0x6000);
    fat[1] = (uint16_t *)(WORKAREA(card) + 0x8000);
    if (errors == 1) {
        if (!CURRENTDIR(card)) {
            CURRENTDIR(card) = dir[currentDir];
            func_800827D0(dir[currentDir], dir[currentDir ^ 1], 0x2000);
            updateDir = 1;
        } else {
            CURRENTFAT(card) = fat[currentFat];
            func_800827D0(fat[currentFat], fat[currentFat ^ 1], 0x2000);
            updateFat = 1;
        }
    }

    map = fat[currentFat ^ 1];
    func_80082874(map, 0, 0x2000);
    for (fileNo = 0; fileNo < 127; fileNo++) {
        uint8_t *ent = CURRENTDIR(card) + fileNo * 0x40;
        if (ent[0] == 0xFF) continue;
        for (iBlock = *(uint16_t *)(ent + 0x36), cBlock = 0; iBlock != 0xFFFF && cBlock < *(uint16_t *)(ent + 0x38); cBlock++) {
            if (iBlock < 5 || CBLOCK(card) <= iBlock || 1 < ++map[iBlock]) return func_8009E464(card, -6);
            iBlock = CURRENTFAT(card)[iBlock];
        }
        if (cBlock != *(uint16_t *)(ent + 0x38) || iBlock != 0xFFFF) return func_8009E464(card, -6);
    }

    cFree = 0;
    for (iBlock = 5; iBlock < CBLOCK(card); iBlock++) {
        uint16_t nextBlock = CURRENTFAT(card)[iBlock];
        if (map[iBlock] == 0) {
            if (nextBlock != 0) {
                CURRENTFAT(card)[iBlock] = 0;
                updateOrphan = 1;
            }
            cFree++;
        } else if (!(5 <= nextBlock && nextBlock < CBLOCK(card)) && nextBlock != 0xFFFF) {
            return func_8009E464(card, -6);
        }
    }
    if (cFree != CURRENTFAT(card)[3]) {
        CURRENTFAT(card)[3] = cFree;
        updateOrphan = 1;
    }
    if (updateOrphan) {                                   // __CARDCheckSum(&fat[2], 0x1FFC, &fat[0], &fat[1]), inlined
        uint16_t *f = CURRENTFAT(card);
        int k;
        f[1] = 0;
        f[0] = 0;
        for (k = 0; k < 0x1FFC / 2; k++) {
            f[0] += f[2 + k];
            f[1] += (uint16_t)~f[2 + k];
        }
        if (f[0] == 0xFFFF) f[0] = 0;
        if (f[1] == 0xFFFF) f[1] = 0;
    }
    func_800827D0(fat[currentFat ^ 1], fat[currentFat], 0x2000);
    if (updateDir) {
        if (xferBytes) *xferBytes = 0x2000;
        return func_8009ECC0(chan, callback);
    }
    if (updateFat | updateOrphan) {
        if (xferBytes) *xferBytes = 0x2000;
        return func_8009EA74(chan, CURRENTFAT(card), callback);
    }
    func_8009E464(card, 0);
    if (callback) {
        int enabled = func_8008B060();
        callback(chan, 0);
        func_8008B088(enabled);
    }
    return 0;
}
}
