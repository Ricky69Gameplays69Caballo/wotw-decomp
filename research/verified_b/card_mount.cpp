// Dolphin CARD CARDMount.c: CARDMountAsync (0x800A0450, func_800A0450), CARDUnmount (0x800A068C, func_800A068C).
#include <stdint.h>
extern "C" {

typedef void (*CARDCallback)(int32_t chan, int32_t result);

int func_8008B060(void);                                   // OSDisableInterrupts
int func_8008B088(int);                                    // OSRestoreInterrupts
uint32_t func_800904E4(int32_t chan);                      // EXIGetState
int func_8008F98C(int32_t chan, void *extCallback);        // EXIAttach
int func_8008FA98(int32_t chan);                           // EXIDetach
void *func_8008F668(int32_t chan, void *cb);               // EXISetExiCallback
void func_800892E0(void *alarm);                           // OSCancelAlarm
int func_80090314(int32_t chan, uint32_t dev, void *cb);   // EXILock
int32_t func_8009FF08(int32_t chan);                       // DoMount
int32_t func_8009E3AC(int32_t chan, uint8_t **card);       // __CARDGetControlBlock

#define CARD(chan) ((uint8_t *)(0x801EF950u + (chan) * 0x110))
#define W(card, off) (*(uint32_t *)((card) + (off)))

int32_t func_800A0450(int32_t chan, void *workArea, CARDCallback detachCallback, CARDCallback attachCallback) {
    uint8_t *card;
    int enabled;

    if (chan < 0 || 2 <= chan) return -128;
    if (*(volatile uint8_t *)0x800030E3u & 0x80) return -3;
    card = CARD(chan);
    enabled = func_8008B060();
    if ((int32_t)W(card, 4) == -1) {                                // card->result == CARD_RESULT_BUSY
        func_8008B088(enabled);
        return -1;
    }
    if (!W(card, 0) && (func_800904E4(chan) & 8)) {                 // not attached, but another device is
        func_8008B088(enabled);
        return -2;
    }
    W(card, 4) = (uint32_t)-1;
    W(card, 0x80) = (uint32_t)workArea;
    W(card, 0xC4) = (uint32_t)detachCallback;                       // extCallback
    W(card, 0xD0) = (uint32_t)(attachCallback ? (void *)attachCallback : (void *)0x8009D480u);   // __CARDDefaultApiCallback
    W(card, 0xCC) = 0;                                              // exiCallback
    if (!W(card, 0) && !func_8008F98C(chan, (void *)0x8009D484u)) {   // __CARDExtHandler
        W(card, 4) = (uint32_t)-3;
        func_8008B088(enabled);
        return -3;
    }
    W(card, 0x24) = 0;                                              // mountStep
    W(card, 0) = 1;                                                 // attached
    func_8008F668(chan, 0);
    func_800892E0(card + 0xE0);
    W(card, 0x84) = 0;                                              // currentDir
    W(card, 0x88) = 0;                                              // currentFat
    func_8008B088(enabled);
    W(card, 0xDC) = 0x800A0318u;                                    // unlockCallback = __CARDMountCallback
    if (!func_80090314(chan, 0, (void *)0x8009D71Cu)) return 0;
    W(card, 0xDC) = 0;
    return func_8009FF08(chan);
}

int32_t func_800A068C(int32_t chan) {
    uint8_t *card;
    int enabled;
    int32_t result = func_8009E3AC(chan, &card);
    if (result < 0) return result;
    card = CARD(chan);
    enabled = func_8008B060();
    if (W(card, 0)) {
        func_8008F668(chan, 0);
        func_8008FA98(chan);
        func_800892E0(card + 0xE0);
        W(card, 0) = 0;
        W(card, 4) = (uint32_t)-3;
        W(card, 0x24) = 0;
    }
    func_8008B088(enabled);
    return 0;
}
}
