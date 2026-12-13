// UNVERIFIED draft. EXI debug-serial link driver: asm_region_8007F4B8 (0x8007F4B8..0x8007F67C incl. the init at 0x8007F4E0),
// func_8007F704 (0x8007F704..0x8007F8C0, read), func_8007F8C0 (0x8007F8C0..0x8007FAB4, write).
// Low-level helpers (not drafted here, inventory entries of their own): 0x8007FAB4 select, 0x8007FACC deselect, 0x8007FAE0 flush/ack,
// 0x8007FB08 DMA transfer (uses 0xCC00682C/6830/6834 = EXI ch2 DMA address/length/control), 0x8007FB1C read byte, 0x8007FB5C write byte,
// 0x8007FB90 read word, 0x8007FBCC write word.
#include "H_common.h"
extern "C" {

static const uint32_t kLink = 0x801ED360u;      // link record: +0 channel/id, +4 id mask bit, +8 mask (low bits), +0xC mask with low 2 bits cleared

// ---- 0x8007F4B8..0x8007F4DC : five redirect pairs  `b 0x8007F454 ; blr`  (each 8 bytes: jump to the shared exit, then a dead blr)
void asm_region_8007F4B8(void) { /* each of 0x8007F4B8, F4C0, F4C8, F4D0, F4D8 is: b 0x8007F454 */ }

// ---- 0x8007F4E0 : link handshake. `callback_out` (r3) receives the address of the 3-word callback record at 0x80183CE4,
// `interrupt_mask_arg` (r4) is stored at 0x80183CE0.  Retries until the peer answers with the signature 'SNDL' (0x534E444C)
// followed by its channel number; then fills the link record at kLink.
void asm_region_8007F4E0(uint32_t *callback_out, uint32_t host_value) {
    const uint32_t previous_int = reinterpret_cast<uint32_t (*)(void)>(0x8008B060u)();     // OSDisableInterrupts
    U32(0x80183CE4u) = 0x80183CE8u;
    *callback_out = 0x80183CE4u;
    U32(0x80183CE0u) = host_value;
    reinterpret_cast<uint32_t (*)(uint32_t)>(0x8008B428u)(0x00018000u);                    // __OSMaskInterrupts
    uint32_t sig, chan;
    do {
        U32(0xCC006828u) = 0;                                                               // clear EXI ch2 params
        reinterpret_cast<void (*)(void)>(0x8007FAB4u)();                                    // select
        while (reinterpret_cast<int32_t (*)(void)>(0x8007FB1Cu)() == 0) reinterpret_cast<void (*)(void)>(0x8007FAE0u)();
        reinterpret_cast<void (*)(void)>(0x8007FAE0u)();
        while (reinterpret_cast<int32_t (*)(void)>(0x8007FB1Cu)() == 0xFF) reinterpret_cast<void (*)(void)>(0x8007FAE0u)();
        reinterpret_cast<void (*)(void)>(0x8007FAE0u)();
        for (int i = 0; i < 4; ++i) reinterpret_cast<void (*)(uint32_t)>(0x8007FB5Cu)(i == 2 ? 4u : i == 3 ? 0x80u : 0u);   // command 0x00 0x00 0x04 0x80 0x00 (probe)
        reinterpret_cast<void (*)(uint32_t)>(0x8007FB5Cu)(0u);
        reinterpret_cast<void (*)(void)>(0x8007FAE0u)();
        while (reinterpret_cast<int32_t (*)(void)>(0x8007FB1Cu)() == 0) reinterpret_cast<void (*)(void)>(0x8007FAE0u)();
        reinterpret_cast<void (*)(void)>(0x8007FAE0u)();
        while (reinterpret_cast<int32_t (*)(void)>(0x8007FB1Cu)() == 0xFF) reinterpret_cast<void (*)(void)>(0x8007FAE0u)();
        reinterpret_cast<void (*)(void)>(0x8007FAE0u)();
        sig  = reinterpret_cast<uint32_t (*)(void)>(0x8007FB90u)();                         // read word 1
        chan = reinterpret_cast<uint32_t (*)(void)>(0x8007FB90u)();                         // read word 2
        for (volatile int spin = 0; spin < 15; ++spin) {}                                   // 15 iteration delay (mtctr/bdnz)
        reinterpret_cast<void (*)(void)>(0x8007FACCu)();                                    // deselect
    } while (sig != 0x534E444Cu);
    U32(kLink + 0) = chan;
    U32(kLink + 4) = 1u << chan;
    const uint32_t mask = 0xFFFFFFFFu >> (0x20u - chan);
    U32(kLink + 8) = mask;
    U32(kLink + 12) = mask & ~3u;
    reinterpret_cast<void (*)(uint32_t)>(0x8008B088u)(previous_int);                        // OSRestoreInterrupts
}

// ---- func_8007F704 : read `length` (r4) bytes from the link into `dst` (r3)
int32_t func_8007F704(uint32_t dst, uint32_t length) {
    reinterpret_cast<void (*)(uint32_t, uint32_t)>(0x80089CF4u)(dst, length);              // DCInvalidateRange(dst, length)
    reinterpret_cast<void (*)(void)>(0x8007FAB4u)();
    while (reinterpret_cast<int32_t (*)(void)>(0x8007FB1Cu)() == 0) reinterpret_cast<void (*)(void)>(0x8007FAE0u)();
    reinterpret_cast<void (*)(void)>(0x8007FAE0u)();
    while (reinterpret_cast<int32_t (*)(void)>(0x8007FB1Cu)() == 0xFF) reinterpret_cast<void (*)(void)>(0x8007FAE0u)();
    reinterpret_cast<void (*)(void)>(0x8007FAE0u)();
    reinterpret_cast<void (*)(uint32_t)>(0x8007FB5Cu)(2u);                                  // command 2 = read
    uint32_t blocks = length >> U32(kLink + 0);                                             // number of whole blocks of (1 << channel) bytes
    uint32_t remaining_mask = length & U32(kLink + 8);
    bool have_tail;
    if (blocks != 0) {
        for (;;) {
            reinterpret_cast<void (*)(void)>(0x8007FAE0u)();
            while (reinterpret_cast<int32_t (*)(void)>(0x8007FB1Cu)() == 0) reinterpret_cast<void (*)(void)>(0x8007FAE0u)();
            reinterpret_cast<void (*)(void)>(0x8007FAE0u)();
            while (reinterpret_cast<int32_t (*)(void)>(0x8007FB1Cu)() == 0xFF) reinterpret_cast<void (*)(void)>(0x8007FAE0u)();
            reinterpret_cast<void (*)(void)>(0x8007FAE0u)();
            const uint32_t block = U32(kLink + 4);
            U32(0xCC00682Cu) = dst; U32(0xCC006830u) = block; U32(0xCC006834u) = 3u;       // DMA read
            reinterpret_cast<void (*)(void)>(0x8007FB08u)();
            dst += block;
            if (--blocks == 0) break;
        }
        remaining_mask = length & U32(kLink + 8);
    }
    have_tail = remaining_mask != 0;
    if (have_tail) {
        reinterpret_cast<void (*)(void)>(0x8007FAE0u)();
        while (reinterpret_cast<int32_t (*)(void)>(0x8007FB1Cu)() == 0) reinterpret_cast<void (*)(void)>(0x8007FAE0u)();
        reinterpret_cast<void (*)(void)>(0x8007FAE0u)();
        while (reinterpret_cast<int32_t (*)(void)>(0x8007FB1Cu)() == 0xFF) reinterpret_cast<void (*)(void)>(0x8007FAE0u)();
        reinterpret_cast<void (*)(void)>(0x8007FAE0u)();
        const uint32_t dma_bytes = length & U32(kLink + 12) & 0xFFE0u;                      // whole 32-byte lines of the tail
        if (dma_bytes != 0) {
            U32(0xCC00682Cu) = dst; U32(0xCC006830u) = dma_bytes; U32(0xCC006834u) = 3u;
            dst += dma_bytes;
            reinterpret_cast<void (*)(uint32_t)>(0x8007FB08u)(dma_bytes & 0x1Fu);
        }
        uint32_t words = length & 0x1Cu, i = 0;
        for (; i < words; i += 4) U32(dst + i) = reinterpret_cast<uint32_t (*)(void)>(0x8007FB90u)();   // read words
        dst += i;
        for (uint32_t j = 0; j < (length & 3u); ++j) U8(dst + j) = static_cast<uint8_t>(reinterpret_cast<uint32_t (*)(void)>(0x8007FB1Cu)());
    }
    for (volatile int spin = 0; spin < 15; ++spin) {}
    reinterpret_cast<void (*)(void)>(0x8007FACCu)();
    return 0;
}

// ---- func_8007F8C0 : write `length` (r4) bytes from `src` (r3) to the link
int32_t func_8007F8C0(uint32_t src, uint32_t length) {
    reinterpret_cast<void (*)(uint32_t, uint32_t)>(0x80089D20u)(src, length);              // DCFlushRange(src, length)
    reinterpret_cast<void (*)(void)>(0x8007FAB4u)();
    while (reinterpret_cast<int32_t (*)(void)>(0x8007FB1Cu)() == 0) reinterpret_cast<void (*)(void)>(0x8007FAE0u)();
    reinterpret_cast<void (*)(void)>(0x8007FAE0u)();
    while (reinterpret_cast<int32_t (*)(void)>(0x8007FB1Cu)() == 0xFF) reinterpret_cast<void (*)(void)>(0x8007FAE0u)();
    reinterpret_cast<void (*)(void)>(0x8007FAE0u)();
    reinterpret_cast<void (*)(uint32_t)>(0x8007FB5Cu)(3u);                                  // command 3 = write
    reinterpret_cast<void (*)(uint32_t)>(0x8007FB5Cu)(length >> 8);                         // length high byte
    reinterpret_cast<void (*)(uint32_t)>(0x8007FB5Cu)(length);                              // length low byte
    uint32_t blocks = length >> 9;                                                          // 512 byte blocks
    uint32_t tail = length & 0x1FFu;
    while (blocks != 0) {
        reinterpret_cast<void (*)(void)>(0x8007FAE0u)();
        while (reinterpret_cast<int32_t (*)(void)>(0x8007FB1Cu)() == 0) reinterpret_cast<void (*)(void)>(0x8007FAE0u)();
        reinterpret_cast<void (*)(void)>(0x8007FAE0u)();
        while (reinterpret_cast<int32_t (*)(void)>(0x8007FB1Cu)() == 0xFF) reinterpret_cast<void (*)(void)>(0x8007FAE0u)();
        reinterpret_cast<void (*)(void)>(0x8007FAE0u)();
        U32(0xCC00682Cu) = src; U32(0xCC006830u) = 0x200u; U32(0xCC006834u) = 7u;          // DMA write
        reinterpret_cast<void (*)(void)>(0x8007FB08u)();
        src += 0x200u; --blocks;
    }
    if (tail != 0) {
        reinterpret_cast<void (*)(void)>(0x8007FAE0u)();
        while (reinterpret_cast<int32_t (*)(void)>(0x8007FB1Cu)() == 0) reinterpret_cast<void (*)(void)>(0x8007FAE0u)();
        reinterpret_cast<void (*)(void)>(0x8007FAE0u)();
        while (reinterpret_cast<int32_t (*)(void)>(0x8007FB1Cu)() == 0xFF) reinterpret_cast<void (*)(void)>(0x8007FAE0u)();
        reinterpret_cast<void (*)(void)>(0x8007FAE0u)();
        const uint32_t dma_bytes = tail & 0x1E0u;
        if (dma_bytes != 0) {
            U32(0xCC00682Cu) = src; U32(0xCC006830u) = dma_bytes; U32(0xCC006834u) = 7u;
            src += dma_bytes;
            reinterpret_cast<void (*)(uint32_t)>(0x8007FB08u)(dma_bytes & 0x1Fu);
        }
        uint32_t words = length & 0x1Cu, i = 0;
        for (; i < words; i += 4) reinterpret_cast<void (*)(uint32_t)>(0x8007FBCCu)(U32(src + i));
        src += i;
        for (uint32_t j = 0; j < (length & 3u); ++j) reinterpret_cast<void (*)(uint32_t)>(0x8007FB5Cu)(U8(src + j));
    }
    for (volatile int spin = 0; spin < 15; ++spin) {}
    reinterpret_cast<void (*)(void)>(0x8007FACCu)();
    return 0;
}
}
