// UNVERIFIED draft (STRUCTURE + HELPERS; the straight-line LFSR stages are summarised). __CARDUnlock (0x800A29D0, 2904 B).
// The routine implements the memory-card "unlock" handshake of the Dolphin SDK (CARDUnlock.c): it reads a challenge from the card
// (ReadArrayUnlock = 0x800A27C8), runs a software stream cipher built from a 31-bit xnor LFSR (exnor_1st / exnor) over the challenge, builds
// a DSP task (the unlock microcode at 0x80097020, 0x160 bytes) and submits it with DSPAddTask (0x800D0A98).  DoneCallback (0x800A3598)
// finishes the unlock when the DSP has produced the key.
#include "H_common.h"
extern "C" {

static inline uint32_t card(uint32_t chan) { return 0x801EF950u + chan * 0x110u; }
#define RAND_SEED   U32(0x802613A0u - 0x7D68u)      // r13-0x7D68 : private LCG state (seeded from the time base)

// one LFSR step to the right: new top bit = xnor of bits 7, 15, 23 (xor'ed with bit 0 of the register as in the SDK source "exnor_1st")
static inline uint32_t lfsr_right(uint32_t r) {
    const uint32_t bit = ~(((r >> 7) ^ r) ^ (r >> 15) ^ (r >> 23)) & 1u;
    return (r >> 1) | (bit << 30);
}
// mirrored step to the left used by the second half of the cipher (exnor with <<)
static inline uint32_t lfsr_left(uint32_t r) {
    const uint32_t bit = ~(((r << 7) ^ r) ^ (r << 15) ^ (r << 23)) >> 30 & 2u;
    return (r << 1) | (bit >> 1);
}
// exnor_1st(data, rshift): applies `rshift` right steps (the compiler unrolled the loop eight times)
static uint32_t exnor_1st(uint32_t data, uint32_t rshift) {
    for (uint32_t i = 0; i < rshift; ++i) data = lfsr_right(data);
    const uint32_t bit = ~(((data >> 7) ^ data) ^ (data >> 15) ^ (data >> 23)) & 1u;
    return data | (bit << 31);                                          // 0x800A2BF0..0x800A2C0C: final top bit
}
static uint32_t exnor(uint32_t data, uint32_t lshift) {
    for (uint32_t i = 0; i < lshift; ++i) data = lfsr_left(data);
    const uint32_t bit = ~(((data << 7) ^ data) ^ (data << 15) ^ (data << 23)) >> 31 & 1u;
    return data | bit;                                                  // 0x800A2D7C..0x800A2D98 : final bottom bit
}
extern uint32_t bitrev(uint32_t x);                                     // 0x800A265C
extern uint32_t DummyLen(void);                                         // 0x800A290C (random 1..31 byte pad, from the tick count)
extern int32_t  ReadArrayUnlock(int32_t chan, uint32_t address, void *buffer, int32_t length, int32_t offset_flag);   // 0x800A27C8

// ---- __CARDUnlock(chan = r3, flashID = r4[12]) : starts the unlock; completion arrives through DoneCallback (0x800A3598)
int32_t __CARDUnlock(int32_t chan, const uint8_t flash_id[12]) {
    const uint32_t cb = card(static_cast<uint32_t>(chan));
    const uint32_t task = cb + 0x30;                                    // embedded DSPTaskInfo (+0x30)
    const uint32_t work = U32(cb + 0x80);                               // work area (0x2000 bytes)
    const uint32_t aligned = (work + 0x2F) & ~0x1Fu;                    // r28 : 32 byte aligned mailbox buffer inside the work area
    const uint32_t task_buffer = aligned + 0x20;                        // r22
    const uint32_t tick = reinterpret_cast<uint32_t (*)(void)>(0x8008E860u)();      // OSGetTick
    RAND_SEED = tick;
    RAND_SEED = RAND_SEED * 0x41C64E6Du + 0x3039u;                      // LCG step
    uint32_t rand = (0x7FED0000u - 0x8000u) | ((RAND_SEED >> 16) & 0x7FFF);        // challenge word: 0x7FECxxxx | random 15 bits, low 12 bits cleared below
    rand &= 0xFFFFF000u;
    const uint32_t dummy1 = DummyLen();                                 // r26 : first dummy length
    uint8_t array[0x20];
    int32_t r = ReadArrayUnlock(chan, rand, array, static_cast<int32_t>(dummy1), 0);
    if (r < 0) return -3;                                               // CARD_RESULT_NOCARD
    // cipher stage 1: advance the LFSR (dummy1*8 + 1) steps from `rand` -> stored at card+0x2C, then bit-reversed in place
    uint32_t state = exnor_1st(rand, dummy1 * 8u + 1u);
    U32(cb + 0x2C) = bitrev(state);
    const uint32_t dummy2 = DummyLen();                                 // r27 : second dummy length
    r = ReadArrayUnlock(chan, 0, array, static_cast<int32_t>(dummy2 + 0x14), 1);
    if (r < 0) return -3;
    // cipher stage 2: XOR the five challenge words with the LFSR state while stepping it (4 left steps between words)
    uint32_t words[5];
    for (int i = 0; i < 5; ++i) words[i] = *reinterpret_cast<uint32_t *>(array + 4 * i);
    state = U32(cb + 0x2C);
    for (int i = 0; i < 5; ++i) {                                       // 0x800A2C50..0x800A3014: five 4-step passes (each ends with the exnor bit fix-up)
        words[i] ^= state;
        for (int s = 0; s < 4; ++s) state = lfsr_left(lfsr_left(state));
        state = exnor(state, 0);
        U32(cb + 0x2C) = state;
    }
    // cipher stage 3: advance by the second dummy length (loops at 0x800A3158..0x800A32CC) and fold in the flash ID (12 bytes) with 8-bit steps
    state = exnor_1st(state, dummy2 * 8u);
    for (int i = 0; i < 12; ++i) {
        state = exnor_1st(state, 8u);
        words[i % 5] ^= static_cast<uint32_t>(flash_id[i]) << ((i % 4) * 8);
    }
    U32(cb + 0x2C) = state;
    // build the DSP request: two words in the mailbox buffer, then flush/invalidate and describe the task
    U32(aligned + 0) = words[0];
    U32(aligned + 4) = words[1];
    U32(task + 0x00) = aligned;                                         // mailbox address
    U32(task + 0x04) = 8;                                               // mailbox length
    U32(task + 0x0C) = task_buffer;                                     // output buffer
    U32(task + 0x08) = 0;
    reinterpret_cast<void (*)(uint32_t, uint32_t)>(0x80089D20u)(aligned, 8);          // DCFlushRange(mailbox, 8)
    reinterpret_cast<void (*)(uint32_t, uint32_t)>(0x80089CF4u)(task_buffer, 4);      // DCInvalidateRange(output, 4)
    reinterpret_cast<void (*)(uint32_t, uint32_t)>(0x80089D20u)(task, 0x10);          // DCFlushRange(request block, 16)
    // DSPTaskInfo fields (starting at card+0x30)
    U32(cb + 0x34) = 0xFF;                                              // priority
    U32(cb + 0x3C) = 0x80097020u - 0x80000000u;                         // iram_mmem_addr: physical address of the unlock microcode
    U32(cb + 0x40) = 0x160;                                             // iram_length
    U32(cb + 0x44) = 0;                                                 // iram_addr
    U16(cb + 0x54) = 0x10;                                              // dram_length
    U32(cb + 0x58) = 0x800A3528u;                                       // init_cb
    U32(cb + 0x5C) = 0;                                                 // res_cb
    U32(cb + 0x60) = 0x800A3598u;                                       // done_cb  (DoneCallback)
    U32(cb + 0x64) = 0;                                                 // req_cb
    reinterpret_cast<void (*)(uint32_t)>(0x800D0A98u)(cb + 0x30);       // DSPAddTask
    U32(reinterpret_cast<uint32_t>(flash_id) + 0) = U32(reinterpret_cast<uint32_t>(flash_id));   // (the flash ID words are returned to the caller's out-array: three words)
    return 0;
}
}
