// Dolphin CARD CARDMount.c: __CARDMountCallback (0x800A0318).
#include <stdint.h>
extern "C" {

typedef void (*CARDCallback)(int32_t chan, int32_t result);

int32_t func_8009FF08(int32_t chan);                        // DoMount
int32_t func_8009F67C(uint8_t *card);                       // __CARDVerify
int func_80090314(int32_t chan, uint32_t dev, void *cb);    // EXILock
void func_800A05F0(int32_t chan, int32_t result);           // DoUnmount
int32_t func_8009E464(uint8_t *card, int32_t result);       // __CARDPutControlBlock

#define __CARDBlock 0x801EF950u

void __CARDMountCallback(int32_t chan, int32_t result) {
    uint8_t *card = (uint8_t *)(__CARDBlock + chan * 0x110);
    CARDCallback callback;

    switch (result) {
    case 0:
        if (++*(int32_t *)(card + 0x24) < 7) {               // ++card->mountStep < CARD_MAX_MOUNT_STEP
            result = func_8009FF08(chan);
            if (0 <= result) return;
        } else {
            result = func_8009F67C(card);
        }
        break;
    case 1:                                                  // CARD_RESULT_UNLOCKED
        *(void **)(card + 0xDC) = (void *)0x800A0318u;       // card->unlockCallback = __CARDMountCallback
        if (!func_80090314(chan, 0, (void *)0x8009D71Cu)) return;
        *(void **)(card + 0xDC) = 0;
        result = func_8009FF08(chan);
        if (0 <= result) return;
        break;
    case -5:
    case -3:
        func_800A05F0(chan, result);
        break;
    }
    callback = *(CARDCallback *)(card + 0xD0);               // card->apiCallback
    *(CARDCallback *)(card + 0xD0) = 0;
    func_8009E464(card, result);
    callback(chan, result);
}
}
