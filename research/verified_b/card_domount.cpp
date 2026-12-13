// Dolphin CARD CARDMount.c: DoMount (0x8009FF08, func_8009FF08).
#include <stdint.h>
extern "C" {

struct CARDControl {                  // 0x110 bytes per slot at 0x801EF950
    int32_t attached;                 // +0x00
    int32_t result;                   // +0x04
    uint16_t size;                    // +0x08
    uint16_t pageSize;                // +0x0A
    int32_t sectorSize;               // +0x0C
    uint16_t cBlock;                  // +0x10
    uint16_t vendorID;                // +0x12
    int32_t latency;                  // +0x14
    uint8_t id[12];                   // +0x18
    int32_t mountStep;                // +0x24
    uint8_t pad28[0x80 - 0x28];
    uint8_t *workArea;                // +0x80
    uint8_t pad84[0x108 - 0x84];
    uint32_t cid;                     // +0x108
    uint8_t pad10c[4];
};

int func_80090524(int32_t chan, uint32_t dev, uint32_t *id);   // EXIGetID
int func_8009FCC0(uint32_t id);                                // IsCard
int32_t func_8009D950(int32_t chan);                           // __CARDClearStatus
int32_t func_8009D860(int32_t chan, uint8_t *status);          // __CARDReadStatus
int func_8008F858(int32_t chan);                               // EXIProbe
int32_t func_800A29D0(int32_t chan, uint8_t *flashID);         // __CARDUnlock
uint8_t *func_8008C69C(void);                                  // __OSLockSramEx
int func_8008CA58(int commit);                                 // __OSUnlockSramEx
int32_t func_8009D7A0(int32_t chan, int enable);               // __CARDEnableInterrupt
void *func_8008F668(int32_t chan, void *cb);                   // EXISetExiCallback
int func_80090408(int32_t chan);                               // EXIUnlock
void func_80089CF4(void *addr, uint32_t len);                  // DCInvalidateRange
int32_t func_800A3998(int32_t chan, uint32_t addr, int32_t length, void *dst, void *cb);   // __CARDRead
int32_t func_8009E464(CARDControl *card, int32_t result);      // __CARDPutControlBlock
void func_800A05F0(int32_t chan, int32_t result);              // DoUnmount

#define __CARDBlock ((CARDControl *)0x801EF950u)
#define SectorSizeTable ((int32_t *)0x80186FC8u)
#define LatencyTable ((int32_t *)0x80186FE8u)
#define __CARDVendorID (*reinterpret_cast<uint16_t *>(0x802613A0u - 0x7D70u))

int32_t func_8009FF08(int32_t chan) {
    CARDControl *card;
    uint32_t id;
    uint8_t status;
    int32_t result;
    uint8_t *sram;
    int i;
    uint8_t checkSum;
    int step;

    card = &__CARDBlock[chan];
    if (card->mountStep == 0) {
        if (func_80090524(chan, 0, &id) == 0) result = -3;
        else if (func_8009FCC0(id)) result = 0;
        else result = -2;
        if (result < 0) goto error;
        card->cid = id;
        card->size = (uint16_t)(id & 0xFC);
        card->sectorSize = SectorSizeTable[(id & 0x3800) >> 11];
        card->cBlock = (uint16_t)((int32_t)((card->size << 20) / 8) / card->sectorSize);
        card->latency = LatencyTable[(id & 0x700) >> 8];
        result = func_8009D950(chan);
        if (result < 0) goto error;
        result = func_8009D860(chan, &status);
        if (result < 0) goto error;
        if (!func_8008F858(chan)) {
            result = -3;
            goto error;
        }
        if (!(status & 0x40)) {
            result = func_800A29D0(chan, card->id);
            if (result < 0) goto error;
            checkSum = 0;
            sram = func_8008C69C();
            for (i = 0; i < 12; i++) {
                sram[chan * 12 + i] = card->id[i];
                checkSum += card->id[i];
            }
            sram[0x26 + chan] = (uint8_t)~checkSum;
            func_8008CA58(1);
            return result;
        } else {
            card->mountStep = 1;
            checkSum = 0;
            sram = func_8008C69C();
            for (i = 0; i < 12; i++) checkSum += sram[chan * 12 + i];
            func_8008CA58(0);
            if (sram[0x26 + chan] != (uint8_t)~checkSum) {
                result = -5;
                goto error;
            }
        }
    }
    if (card->mountStep == 1) {
        if (card->cid == 0x80000004u) {
            uint16_t vendorID;
            sram = func_8008C69C();
            vendorID = *(uint16_t *)(sram + chan * 12);
            func_8008CA58(0);
            if (__CARDVendorID == 0xFFFF || vendorID != __CARDVendorID) {
                result = -2;
                goto error;
            }
        }
        card->mountStep = 2;
        result = func_8009D7A0(chan, 1);
        if (result < 0) goto error;
        func_8008F668(chan, (void *)0x8009D55Cu);       // __CARDExiHandler
        func_80090408(chan);
        func_80089CF4(card->workArea, 0xA000);
    }
    step = card->mountStep - 2;
    result = func_800A3998(chan, (uint32_t)card->sectorSize * step, 0x2000, card->workArea + 0x2000 * step, (void *)0x800A0318u);
    if (result < 0) func_8009E464(card, result);
    return result;

error:
    func_80090408(chan);
    func_800A05F0(chan, result);
    return result;
}
}
