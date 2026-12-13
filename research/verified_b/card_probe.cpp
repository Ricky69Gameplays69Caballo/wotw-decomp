// Dolphin CARD CARDMount.c: CARDProbeEx (0x8009FD8C, func_8009FD8C).
#include <stdint.h>
extern "C" {

int func_8008B060(void);                         // OSDisableInterrupts
int func_8008B088(int);                          // OSRestoreInterrupts
int32_t func_8008F8D8(int32_t chan);             // EXIProbeEx
uint32_t func_800904E4(int32_t chan);            // EXIGetState
int func_80090524(int32_t chan, uint32_t dev, uint32_t *id);   // EXIGetID
int func_8009FCC0(uint32_t id);                  // IsCard

#define __CARDBlock 0x801EF950u
#define SectorSizeTable ((int32_t *)0x80186FC8u)

int32_t func_8009FD8C(int32_t chan, int32_t *memSize, int32_t *sectorSize) {
    uint32_t id;
    uint8_t *card;
    int enabled;
    int32_t result;
    int32_t probe;

    if (chan < 0 || 2 <= chan) return -128;
    if (*(volatile uint8_t *)0x800030E3u & 0x80) return -3;
    card = (uint8_t *)(__CARDBlock + chan * 0x110);
    enabled = func_8008B060();
    probe = func_8008F8D8(chan);
    if (probe == -1) {
        result = -3;
    } else if (probe == 0) {
        result = -1;
    } else if (*(int32_t *)card) {                    // card->attached
        if (*(int32_t *)(card + 0x24) < 1) {         // card->mountStep
            result = -1;
        } else {
            if (memSize) *memSize = *(uint16_t *)(card + 8);
            if (sectorSize) *sectorSize = *(int32_t *)(card + 0xC);
            result = 0;
        }
    } else if (func_800904E4(chan) & 8) {
        result = -2;
    } else if (!func_80090524(chan, 0, &id)) {
        result = -1;
    } else if (func_8009FCC0(id)) {
        if (memSize) *memSize = (int32_t)(id & 0xFC);
        if (sectorSize) *sectorSize = SectorSizeTable[(id & 0x3800) >> 11];
        result = 0;
    } else {
        result = -2;
    }
    func_8008B088(enabled);
    return result;
}
}
