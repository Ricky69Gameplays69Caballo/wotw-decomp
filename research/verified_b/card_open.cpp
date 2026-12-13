// Dolphin CARD. CARDOpen (0x800A1390) finds an accessible directory entry with the file name and fills the file
// info (channel, file number, offset 0, start block), rejecting a broken start block. 0x800A14AC returns 0.
// CreateCallbackFat (0x800A14B4) completes CARDCreate once the FAT is written: it fills the new directory entry
// (game code / company from the disk ID, permissions, start block, empty icon and comment, creation time in
// seconds from OSGetTime), updates the file info and writes the directory; any failure releases the control block
// and is reported to the user callback.
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define H(a) (*(volatile uint16_t *)(uint32_t)(a))
#define B(a) (*(volatile uint8_t *)(uint32_t)(a))
#define CARD_BLOCK 0x801EF950u
#define CARD_RESULT_NOCARD (-3)
#define CARD_RESULT_NOFILE (-4)
#define CARD_RESULT_BROKEN (-6)
#define BUS_CLOCK W(0x800000F8u)

extern "C" {
int func_8009E3AC(int chan, uint8_t **card);                    // __CARDGetControlBlock
int func_8009E464(uint8_t *card, int result);                   // __CARDPutControlBlock
uint8_t *func_8009EB20(uint8_t *card);                          // __CARDGetDirBlock
int func_800A0F84(uint8_t *card, uint8_t *ent);                 // __CARDAccess
int func_800A0F1C(uint8_t *ent, const char *fileName);          // __CARDCompareFileName
void *func_800827D0(void *dst, const void *src, uint32_t n);    // memcpy
uint64_t func_8008E848(void);                                   // OSGetTime
int64_t func_8007FF50(int64_t a, int64_t b);                    // __div2i
int func_8009ECC0(int chan, void *callback);                    // __CARDUpdateDir
}

extern "C" int func_800A1390(int chan, const char *fileName, uint8_t *fileInfo) {
    uint8_t *card;
    int result, fileNo;
    W(fileInfo) = 0xFFFFFFFF;
    result = func_8009E3AC(chan, &card);
    if (result < 0)
        return result;
    if (W(card) == 0) {
        result = CARD_RESULT_NOCARD;
    } else {
        uint8_t *ent = func_8009EB20(card);
        int i;
        for (i = 0; i < 127; i++, ent += 0x40) {
            if (func_800A0F84(card, ent) >= 0 && func_800A0F1C(ent, fileName) != 0) {
                fileNo = i;
                result = 0;
                break;
            }
        }
        if (i == 127)
            result = CARD_RESULT_NOFILE;
    }
    if (result >= 0) {
        uint8_t *ent = func_8009EB20(card) + fileNo * 0x40;
        uint16_t start = H(ent + 0x36);
        if (start < 5 || start >= H(card + 0x10)) {
            result = CARD_RESULT_BROKEN;
        } else {
            W(fileInfo + 0) = chan;
            W(fileInfo + 4) = fileNo;
            W(fileInfo + 8) = 0;
            H(fileInfo + 0x10) = H(ent + 0x36);
        }
    }
    return func_8009E464(card, result);
}

extern "C" int func_800A14AC(void) {
    return 0;
}

extern "C" void func_800A14B4(int chan, int result) {
    uint8_t *card = (uint8_t *)(CARD_BLOCK + chan * 0x110);
    uint32_t callback = W(card + 0xD0);
    W(card + 0xD0) = 0;
    if (result >= 0) {
        uint8_t *ent = func_8009EB20(card) + H(card + 0xBC) * 0x40;
        func_800827D0(ent, (void *)W(card + 0x10C), 4);
        func_800827D0(ent + 4, (void *)(W(card + 0x10C) + 4), 2);
        B(ent + 0x34) = 4;
        B(ent + 0x35) = 0;
        H(ent + 0x36) = H(card + 0xBE);
        B(ent + 7) = 0;
        W(ent + 0x2C) = 0xFFFFFFFF;
        H(ent + 0x30) = 0;
        H(ent + 0x32) = 0;
        W(ent + 0x3C) = 0xFFFFFFFF;
        H(ent + 0x32) = (H(ent + 0x32) & ~3) | 1;
        W(W(card + 0xC0) + 8) = 0;
        H(W(card + 0xC0) + 0x10) = H(ent + 0x36);
        uint32_t ticks_per_sec = BUS_CLOCK >> 2;
        W(ent + 0x28) = (uint32_t)func_8007FF50((int64_t)func_8008E848(), ticks_per_sec);
        result = func_8009ECC0(chan, (void *)callback);
        if (result >= 0)
            return;
    }
    func_8009E464(card, result);
    if (callback != 0)
        ((void (*)(int, int))callback)(chan, result);
}
