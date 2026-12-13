// Dolphin CARD: __CARDGetFileNo (0x800A1240). Looks the file name up among the 127 directory entries the game may
// access (__CARDAccess inlined: a used entry whose game code and company match the card's disk ID, or any entry
// when the disk ID is __CARDDiskNone 0x801EFB70) with __CARDCompareFileName inlined (32 characters).
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define CARD_RESULT_NOCARD (-3)
#define CARD_RESULT_NOFILE (-4)
#define CARD_RESULT_NOPERM (-10)
#define CARD_DISK_NONE 0x801EFB70u

extern "C" {
uint8_t *func_8009EB20(uint8_t *card);                          // __CARDGetDirBlock
int func_800C91D4(const void *a, const void *b, uint32_t n);    // memcmp
}

extern "C" int func_800A1240(uint8_t *card, const char *fileName, int *fileNo) {
    if (W(card) == 0)
        return CARD_RESULT_NOCARD;
    uint8_t *ent = func_8009EB20(card);
    for (int i = 0; i < 127; i++, ent += 0x40) {
        uint8_t *id = (uint8_t *)W(card + 0x10C);
        int access;
        if (ent[0] == 0xFF)
            access = CARD_RESULT_NOFILE;
        else if ((uint32_t)id == CARD_DISK_NONE ||
                 (func_800C91D4(ent, id, 4) == 0 && func_800C91D4(ent + 4, id + 4, 2) == 0))
            access = 0;
        else
            access = CARD_RESULT_NOPERM;
        if (access < 0)
            continue;
        const char *entName = (const char *)ent + 8;
        const char *name = fileName;
        int same;
        int n = 32;
        for (;;) {
            if (--n < 0) {
                same = *name == 0;
                break;
            }
            char c1 = *entName++;
            char c2 = *name++;
            if ((signed char)c1 != (signed char)c2) {
                same = 0;
                break;
            }
            if (c2 == 0) {
                same = 1;
                break;
            }
        }
        if (same) {
            *fileNo = i;
            return 0;
        }
    }
    return CARD_RESULT_NOFILE;
}
