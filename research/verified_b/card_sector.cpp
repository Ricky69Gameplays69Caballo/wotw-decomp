// Dolphin CARD helpers. CARDGetSectorSize (0x8009E648) gets the channel's control block, reports its sector size (+0xC)
// and releases the block (__CARDPutControlBlock: an attached card's result becomes READY, a busy unattached one
// too). 0x8009E6CC reports whether a slot is usable: channels other than 0 always, channel 0 unless device 0 is
// absent or device 1 is present (0x800A068C returns -1 for none). __CARDUpdateDir (0x8009ECC0) bumps the directory
// check code, re-checksums and flushes the directory block and erases its sector before rewriting it
// (completion 0x8009EBF8).
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define H(a) (*(volatile uint16_t *)(uint32_t)(a))
#define CARD_BLOCK 0x801EF950u
#define CARD_RESULT_BUSY (-1)
#define CARD_RESULT_NOCARD (-3)

extern "C" {
int func_8009E3AC(int chan, uint32_t *card);                    // __CARDGetControlBlock
int func_8008B060(void);                                        // OSDisableInterrupts
int func_8008B088(int level);                                   // OSRestoreInterrupts
int func_800A068C(int dev);
void func_8009ED84(void *ptr, int len, uint16_t *checksum, uint16_t *checksumInv);   // __CARDCheckSum
void func_80089D50(void *addr, uint32_t len);                   // DCStoreRange
int func_8009E1E0(int chan, uint32_t addr, void *callback);     // __CARDEraseSector
}

extern "C" int func_8009E648(int chan, uint32_t *size) {
    uint32_t card;
    int result = func_8009E3AC(chan, &card);
    if (result < 0)
        return result;
    *size = W(card + 0xC);
    uint32_t c = card;
    int enabled = func_8008B060();
    if (W(c) != 0)
        W(c + 4) = 0;
    else if ((int)W(c + 4) == CARD_RESULT_BUSY)
        W(c + 4) = 0;
    func_8008B088(enabled);
    return 0;
}

extern "C" int func_8009E6CC(int chan) {
    if (chan != 0)
        return 1;
    if (func_800A068C(0) == -1)
        return 0;
    if (func_800A068C(1) != -1)
        return 1;
    return 0;
}

extern "C" int func_8009ECC0(int chan, void *callback) {
    uint32_t card = CARD_BLOCK + chan * 0x110;
    if (W(card) == 0)
        return CARD_RESULT_NOCARD;
    uint8_t *dir = (uint8_t *)W(card + 0x84);
    H(dir + 0x1FFA) = (int16_t)H(dir + 0x1FFA) + 1;
    func_8009ED84(dir, 0x1FFC, (uint16_t *)(dir + 0x1FFC), (uint16_t *)(dir + 0x1FFE));
    func_80089D50(dir, 0x2000);
    W(card + 0xD8) = (uint32_t)callback;
    return func_8009E1E0(chan, W(card + 0xC) * (((uint32_t)dir - W(card + 0x80)) >> 13), (void *)0x8009EBF8u);
}
