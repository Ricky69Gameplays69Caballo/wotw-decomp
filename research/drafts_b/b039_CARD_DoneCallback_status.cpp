// UNVERIFIED draft. DoneCallback (0x800A3598, 0x800A3598..0x800A38BC): DSP completion callback of the card unlock.
// (Related: __CARDUnlock in b038, __CARDReadStatus 0x8009D860, EXIProbe 0x8008F858, EXIUnlock 0x80090408, __CARDMountCallback 0x800A0318.)
#include "H_common.h"
extern "C" {

static inline uint32_t card(uint32_t chan) { return 0x801EF950u + chan * 0x110u; }
extern uint32_t DummyLen(void);                                         // 0x800A290C
extern int32_t  ReadArrayUnlock(int32_t chan, uint32_t address, void *buffer, int32_t length, int32_t flag);   // 0x800A27C8
extern void __CARDMountCallback(int32_t chan, int32_t result);          // 0x800A0318

static inline uint32_t lfsr_left(uint32_t r) {                          // same left-shifting xnor LFSR step as in b038
    const uint32_t bit = (~(((r << 7) ^ r) ^ (r << 15) ^ (r << 23)) >> 30) & 2u;
    return (r << 1) | (bit >> 1);
}

// ---- DoneCallback(task = r3)
// Finds the card channel from the task pointer (channel c when task == &card[c].task, i.e. card base + c*0x110 + 0x30), reads the key word the DSP
// stored 0x20 bytes into the aligned work buffer, performs a second challenge read with it, then checks the card status and finishes the mount.
void DoneCallback(uint32_t task) {
    int32_t chan = 0;
    uint32_t cb = card(0);
    if (task != cb + 0x30) {
        cb = card(1); chan = 1;                       // r29 := card block 1
        if (task != card(0) + 0x140) chan = 2;        // task is neither card0's nor card1's DSPTaskInfo: channel 2 (the control block stays card(1): original quirk)
    }
    const uint32_t work = (U32(cb + 0x80) + 0x2F) & ~0x1Fu;
    const uint32_t key = U32(work + 0x20);                              // r30 : result of the DSP program
    const uint32_t dummy = DummyLen();                                  // r28
    uint8_t scratch[0x30];
    // third challenge read: address = (key ^ card->scramble) with the low 16 bits cleared
    int32_t r = ReadArrayUnlock(chan, (key ^ U32(cb + 0x2C)) & 0xFFFF0000u, scratch + 4, static_cast<int32_t>(dummy), 1);
    if (r < 0) {
        reinterpret_cast<void (*)(int32_t)>(0x80090408u)(chan);         // EXIUnlock(chan)
        __CARDMountCallback(chan, -3);                                  // CARD_RESULT_NOCARD
        return;
    }
    // advance the scramble by ((card->latency + dummy + 4) * 8 + 1) LFSR steps (the compiler unrolled by eight, 0x800A3688..0x800A37C8)
    uint32_t state = U32(cb + 0x2C);
    const uint32_t steps = (U32(cb + 0x14) + dummy + 4u) * 8u + 1u;
    for (uint32_t i = 0; i < steps; ++i) state = lfsr_left(state);
    state |= ((~(((state << 7) ^ state) ^ (state << 15) ^ (state << 23)) >> 31) & 1u);
    U32(cb + 0x2C) = state;
    // fourth read, with a fresh dummy length and the key's low half shifted up
    const uint32_t dummy2 = DummyLen();
    r = ReadArrayUnlock(chan, ((key << 16) ^ U32(cb + 0x2C)) & 0xFFFF0000u, scratch + 4, static_cast<int32_t>(dummy2), 1);
    if (r < 0) {
        reinterpret_cast<void (*)(int32_t)>(0x80090408u)(chan);
        __CARDMountCallback(chan, -3);
        return;
    }
    // read the card status register; verify the card is still present
    uint8_t status[4];
    int32_t status_result = reinterpret_cast<int32_t (*)(int32_t, uint8_t *)>(0x8009D860u)(chan, status);   // __CARDReadStatus
    if (!reinterpret_cast<int32_t (*)(int32_t)>(0x8008F858u)(chan)) {                                       // EXIProbe: card removed meanwhile
        reinterpret_cast<void (*)(int32_t)>(0x80090408u)(chan);
        __CARDMountCallback(chan, -3);
        return;
    }
    if (status_result == 0 && (status[0] & 0x40) == 0) {                // status OK but the "unlocked" bit (0x40) is still clear: the key was wrong
        reinterpret_cast<void (*)(int32_t)>(0x80090408u)(chan);
        status_result = -5;                                             // CARD_RESULT_IOERROR
    }
    __CARDMountCallback(chan, status_result);
}
}
