// Dolphin CARD CARDBios.c: Retry (0x8009DAA0, func_8009DAA0) with SetupTimeoutAlarm inlined.
#include <stdint.h>
extern "C" {
typedef int64_t OSTime;

struct CARDControl {                  // 0x110 bytes per slot at 0x801EF950
    uint8_t pad0[0xC];
    int32_t sectorSize;               // +0x0C
    uint8_t pad10[4];
    int32_t latency;                  // +0x14
    uint8_t pad18[0x80 - 0x18];
    uint8_t *workArea;                // +0x80
    uint8_t pad84[0x94 - 0x84];
    uint8_t cmd[9];                   // +0x94
    uint8_t pad9d[3];
    int32_t cmdlen;                   // +0xA0
    uint32_t mode;                    // +0xA4
    uint8_t padA8[0xB4 - 0xA8];
    void *buffer;                     // +0xB4
    uint8_t padB8[0xE0 - 0xB8];
    uint8_t alarm[0x28];              // +0xE0
    uint8_t pad108[0x110 - 0x108];
};

int func_8008FB54(int chan, int dev, int freq);                    // EXISelect
int func_8008FC80(int chan);                                       // EXIDeselect
int func_80090408(int chan);                                       // EXIUnlock
int func_8008F248(int chan, void *buf, int len, int type);         // EXIImmEx
int func_8008F2E8(int chan, void *buf, int len, int type, void *cb);   // EXIDma
void func_800892E0(void *alarm);                                   // OSCancelAlarm
void func_80089278(void *alarm, OSTime tick, void *handler);       // OSSetAlarm

#define __CARDBlock ((CARDControl *)0x801EF950u)
#define OS_TIMER_CLOCK (*(volatile uint32_t *)0x800000F8u / 4)
#define TimeoutHandler ((void *)0x8009D9FCu)
#define TransferCallback ((void *)0x8009D674u)

static void SetupTimeoutAlarm(CARDControl *card) {
    func_800892E0(card->alarm);
    switch (card->cmd[0]) {
    case 0xF2:
        func_80089278(card->alarm, (OSTime)(100 * (OS_TIMER_CLOCK / 1000)), TimeoutHandler);
        break;
    case 0xF3:
        break;
    case 0xF1:
    case 0xF4:
        func_80089278(card->alarm, (OSTime)2 * (OSTime)OS_TIMER_CLOCK * (OSTime)(card->sectorSize / 0x2000), TimeoutHandler);
        break;
    }
}

int func_8008B060(void);                                           // OSDisableInterrupts
int func_8008B088(int);                                            // OSRestoreInterrupts
int func_80090314(int chan, int dev, void *cb);                    // EXILock

// __CARDStart (0x8009DDDC, func_8009DDDC)
int32_t func_8009DDDC(int32_t chan, void *txCallback, void *exiCallback) {
    int enabled;
    CARDControl *card;
    int32_t result;

    enabled = func_8008B060();
    card = &__CARDBlock[chan];
    if (*(int32_t *)card == 0) {                                   // card->attached
        result = -3;
    } else {
        if (txCallback) *(void **)((uint8_t *)card + 0xC8) = txCallback;
        if (exiCallback) *(void **)((uint8_t *)card + 0xCC) = exiCallback;
        *(void **)((uint8_t *)card + 0xDC) = (void *)0x8009DCCCu;   // unlockCallback = UnlockedCallback
        if (!func_80090314(chan, 0, (void *)0x8009D71Cu)) {         // __CARDUnlockedHandler
            result = -1;
        } else {
            *(void **)((uint8_t *)card + 0xDC) = 0;
            if (!func_8008FB54(chan, 0, 4)) {
                func_80090408(chan);
                result = -3;
            } else {
                SetupTimeoutAlarm(card);
                result = 0;
            }
        }
    }
    func_8008B088(enabled);
    return result;
}

int32_t func_8009DAA0(int32_t chan) {
    CARDControl *card = &__CARDBlock[chan];
    if (!func_8008FB54(chan, 0, 4)) {
        func_80090408(chan);
        return -3;
    }
    SetupTimeoutAlarm(card);
    if (!func_8008F248(chan, card->cmd, card->cmdlen, 1)) {
        func_8008FC80(chan);
        func_80090408(chan);
        return -3;
    }
    if (card->cmd[0] == 0x52 && !func_8008F248(chan, card->workArea + 0x200, card->latency, 1)) {
        func_8008FC80(chan);
        func_80090408(chan);
        return -3;
    }
    if (card->mode == 0xFFFFFFFFu) {
        func_8008FC80(chan);
        func_80090408(chan);
        return 0;
    }
    if (!func_8008F2E8(chan, card->buffer, (card->cmd[0] == 0x52) ? 0x200 : 0x80, card->mode, TransferCallback)) {
        func_8008FC80(chan);
        func_80090408(chan);
        return -3;
    }
    return 0;
}
}
