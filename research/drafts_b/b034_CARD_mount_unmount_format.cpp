// UNVERIFIED draft. __CARDMountCallback (0x800A0318, 312 B), func_800A068C = CARDUnmount (0x800A068C, 496 B incl. neighbours),
// func_800A087C = __CARDFormatRegion (0x800A087C, 1624 B).
// CARDControl blocks: base 0x801EF950, stride 0x110; layout used here: +0x00 attached, +0x04 result, +0x0C sector size, +0x10 ?, +0x24 retry count,
// +0x28 block count, +0x80 work-area pointer, +0xD0 api callback, +0xDC exi callback, +0xE0 alarm (OSAlarm).
#include "H_common.h"
extern "C" {

static inline uint32_t card(uint32_t chan) { return 0x801EF950u + chan * 0x110u; }

// ---- __CARDMountCallback(chan = r3, result = r4)
// Drives the mount state machine: result  -3 (no card) / -5 (bad card) fail at once; 0 (ok): retry counter at +0x24 counts up to 7 attempts, each
// restarting func_8009FF08 (mount worker); after 7 failures __CARDVerify (func_8009F67C) decides; 1 (EXI attached): lock the channel with
// EXILock(chan, 0, callback 0x80090000-0x28E4) and start the mount worker; any other value ends with the user callback.
void __CARDMountCallback(int32_t chan, int32_t result) {
    const uint32_t cb = card(static_cast<uint32_t>(chan));
    typedef void (*ApiCallback)(int32_t chan, int32_t result);
    int32_t r = result;
    if (r == -3 || r == -5) {
        reinterpret_cast<void (*)(int32_t, int32_t)>(0x800A05F0u)(chan, r);                 // __CARDMountFailed: release the channel
    } else if (r == 1) {                                                                    // card physically attached
        U32(cb + 0xDC) = 0x80090000u + 0x318;                                                 // exi callback := this function
        if (!reinterpret_cast<int (*)(int32_t, int, uint32_t)>(0x80090314u)(chan, 0, 0x80090000u - 0x28E4u)) return;   // EXILock failed: wait for the callback
        U32(cb + 0xDC) = 0;
        r = reinterpret_cast<int32_t (*)(int32_t)>(0x8009FF08u)(chan);                      // start the mount worker
        if (r >= 0) return;                                                                 // started: the worker will call back
    } else if (r >= 0 && r < 1) {                                                           // r == 0: transfer finished, maybe retry
        U32(cb + 0x24) = U32(cb + 0x24) + 1;
        if (static_cast<int32_t>(U32(cb + 0x24)) < 7) {
            r = reinterpret_cast<int32_t (*)(int32_t)>(0x8009FF08u)(chan);
            if (r >= 0) return;
        } else {
            r = reinterpret_cast<int32_t (*)(uint32_t)>(0x8009F67Cu)(cb);                   // __CARDVerify
        }
    }
    // common completion: take the user callback, clear it, release the control block with the result and call the user back
    ApiCallback user = reinterpret_cast<ApiCallback>(U32(cb + 0xD0));
    U32(cb + 0xD0) = 0;
    reinterpret_cast<void (*)(uint32_t, int32_t)>(0x8009E464u)(cb, r);                       // __CARDPutControlBlock(card, result)
    user(chan, r);
}

// ---- CARDUnmount(chan = r3) : returns 0 (or the error from __CARDGetControlBlock)
int32_t CARDUnmount(int32_t chan) {
    uint32_t block;
    const int32_t status = reinterpret_cast<int32_t (*)(int32_t, uint32_t *)>(0x8009E3ACu)(chan, &block);   // __CARDGetControlBlock
    if (status < 0) return status;
    const uint32_t cb = card(static_cast<uint32_t>(chan));
    const uint32_t ie = reinterpret_cast<uint32_t (*)(void)>(0x8008B060u)();                // OSDisableInterrupts
    if (U32(cb) != 0) {                                                                      // card attached
        reinterpret_cast<void (*)(int32_t, int)>(0x8008F668u)(chan, 0);                      // EXISetExiCallback(chan, NULL)
        reinterpret_cast<void (*)(int32_t)>(0x8008FA98u)(chan);                              // EXIDetach
        reinterpret_cast<void (*)(uint32_t)>(0x800892E0u)(cb + 0xE0);                        // OSCancelAlarm(&card->alarm)
        U32(cb) = 0; U32(cb + 4) = 0xFFFFFFFDu; U32(cb + 0x24) = 0;                          // detached, result = -3 (NOCARD)
    }
    reinterpret_cast<void (*)(uint32_t)>(0x8008B088u)(ie);                                   // OSRestoreInterrupts
    return 0;
}

// ---- __CARDFormatRegion(chan = r3, encoding = r4, callback = r5) : formats the card (writes the header, directory and block-allocation areas)
// The card header's 12-byte serial number is generated with a linear congruential generator seeded from the system time:
//   seed(64 bit) = OSGetTime();  per byte: x = (seed * 0x41C64E6D + 0x3039) >> 16 ;  header[i] = low byte of x + sram_serial[i] ;
//   seed = ((x * 0x41C64E6D + 0x3039) >> 16) & 0x7FFF      (two LCG steps per output byte; the same pair of steps is used for the final 4 + 8 bytes)
int32_t __CARDFormatRegion(int32_t chan, uint16_t encoding, void (*callback)(int32_t, int32_t)) {
    uint32_t block;
    int32_t status = reinterpret_cast<int32_t (*)(int32_t, uint32_t *)>(0x8009E3ACu)(chan, &block);
    if (status < 0) return status;
    const uint32_t work = U32(block + 0x80);                                                  // 0xA000 byte work area: header + 2 dir + 2 FAT
    reinterpret_cast<void *(*)(void *, int, uint32_t)>(0x80082874u)(reinterpret_cast<void *>(work), 0xFF, 0x2000);   // memset(header, 0xFF, 0x2000)
    const uint16_t rtc_counter = U16(0xCC00206Eu);                                            // VI line counter, mixed into the serial
    U16(work + 0x24) = encoding;                                                              // header->encoding
    uint8_t *sram = reinterpret_cast<uint8_t *(*)(void)>(0x8008C640u)();                      // __OSLockSram
    U32(work + 0x14) = U32(reinterpret_cast<uint32_t>(sram) + 0xC);                           // sram->counterBias
    U32(work + 0x18) = sram[0x12];                                                            // sram->language
    reinterpret_cast<void (*)(int)>(0x8008CA34u)(0);                                          // __OSUnlockSram(false)
    const uint64_t time = reinterpret_cast<uint64_t (*)(void)>(0x8008E848u)();                // OSGetTick-wide time (r20:r21)
    uint64_t seed = time;
    const uint8_t *serial = reinterpret_cast<uint8_t *(*)(void)>(0x8008C69Cu)() + chan * 12u; // __OSLockSramEx()->flashID[chan]
    auto step = [](uint64_t s) { return (s * 0x41C64E6Du + 0x3039u) >> 16; };
    for (int i = 0; i < 12; ++i) {
        const uint64_t x = step(seed);
        U8(work + i) = static_cast<uint8_t>(x + serial[i]);
        seed = step(x) & 0x7FFF;
    }
    reinterpret_cast<void (*)(int)>(0x8008CA58u)(0);                                          // __OSUnlockSramEx(false)
    U32(work + 0x1C) = rtc_counter;                                                           // header->time bits
    U32(work + 0x10) = static_cast<uint32_t>(time);
    U32(work + 0x0C) = static_cast<uint32_t>(time >> 32);
    U16(work + 0x20) = 0;                                                                     // header->size placeholder
    U16(work + 0x22) = U16(U32(block + 0) + 0);                                               // header->deviceID (from card id at +8 of the control block's id record)
    reinterpret_cast<void (*)(void *, uint32_t, void *, void *)>(0x8009ED84u)(reinterpret_cast<void *>(work), 0x1FC, reinterpret_cast<void *>(work + 0x1FC), reinterpret_cast<void *>(work + 0x1FE));   // __CARDCheckSum(header)
    // directories (2 copies at +0x2000, +0x4000): all-0xFF with the update counter field cleared, checksummed
    for (int16_t i = 0; i < 2; ++i) {
        const uint32_t dir = work + (static_cast<uint32_t>(i) + 1u) * 0x2000u;
        reinterpret_cast<void *(*)(void *, int, uint32_t)>(0x80082874u)(reinterpret_cast<void *>(dir), 0xFF, 0x2000);
        U16(dir + 0x1FFA) = static_cast<uint16_t>(i);                                         // dirblock.checkCode = copy index
        reinterpret_cast<void (*)(void *, uint32_t, void *, void *)>(0x8009ED84u)(reinterpret_cast<void *>(dir), 0x1FFC, reinterpret_cast<void *>(dir + 0x1FFC), reinterpret_cast<void *>(dir + 0x1FFE));
    }
    // block allocation maps (2 copies at +0x6000, +0x8000): zeroed, updated=0, freeBlocks = (cardSize - 5), lastAlloc = 4
    for (int16_t i = 0; i < 2; ++i) {
        const uint32_t fat = work + (static_cast<uint32_t>(i) + 3u) * 0x2000u;
        reinterpret_cast<void *(*)(void *, int, uint32_t)>(0x80082874u)(reinterpret_cast<void *>(fat), 0, 0x2000);
        U16(fat + 4) = static_cast<uint16_t>(i);                                              // checkCode
        U16(fat + 6) = static_cast<uint16_t>(U16(block + 0x10) - 5);                          // freeBlocks
        U16(fat + 8) = 4;                                                                     // lastAlloc
        reinterpret_cast<void (*)(void *, uint32_t, void *, void *)>(0x8009ED84u)(reinterpret_cast<void *>(fat + 4), 0x1FFC, reinterpret_cast<void *>(fat), reinterpret_cast<void *>(fat + 2));
    }
    U32(block + 0xD0) = callback ? reinterpret_cast<uint32_t>(callback) : 0x80090000u - 0x2B80u;   // default: __CARDDefaultApiCallback
    reinterpret_cast<void (*)(void *, uint32_t)>(0x80089D50u)(reinterpret_cast<void *>(U32(block + 0x80)), 0x10000u - 0x6000u);      // DCStoreRange(work, 0xA000)
    U32(block + 0x28) = 0;                                                                    // current write sector
    const int32_t started = reinterpret_cast<int32_t (*)(int32_t, uint32_t, uint32_t)>(0x8009E1E0u)(chan, U32(block + 0xC) * U32(block + 0x28), 0x80090000u + 0x738);   // __CARDEraseSector(chan, addr, __CARDFormatRegionCallback)
    if (started < 0) reinterpret_cast<void (*)(uint32_t, int32_t)>(0x8009E464u)(block, started);
    return started;
}
}
