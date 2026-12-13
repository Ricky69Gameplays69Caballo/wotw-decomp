// UNVERIFIED draft. func_800CB174 (0x800CB174, 772 B): the mixer's per-frame work function (AX frame), including profiling timestamps.
#include "H_common.h"
extern "C" {

// Profile record at 0x801D2000+0x4A50 (= lis(-0x7fdd) - 0x2D60 base + 0x4A50): eight 64-bit time-base stamps, 8 bytes each
static const uint32_t kBase = 0x80230000u - 0x2D60u;
static inline void stamp(uint32_t slot) {                                  // slot offset within the profile record (0x4A50, 0x4A58, ...)
    const uint64_t t = reinterpret_cast<uint64_t (*)(void)>(0x8008E848u)();    // OSGetTime
    U32(kBase + slot) = static_cast<uint32_t>(t >> 32); U32(kBase + slot + 4) = static_cast<uint32_t>(t);
}

void func_800CB174(uint32_t request /* r3: DSP mailbox word / frame token */) {
    stamp(0x4A50);                                                         // frame start
    reinterpret_cast<void (*)(uint32_t)>(0x800CC59Cu)(request);            // fetch results of the previous DSP frame (voice parameter sync)
    reinterpret_cast<void (*)(void)>(0x800CB98Cu)();                       // service pending voice start/stop requests
    const uint32_t next_command_list = reinterpret_cast<uint32_t (*)(void)>(0x800CAA4Cu)();    // address of the command list being built for the NEXT frame
    // DSP handshake: send the mailbox word 0xBABE0180 (magic | opcode), wait for the DSP to acknowledge (poll 0x800D0980 until it reads 0), then send the address
    reinterpret_cast<void (*)(uint32_t)>(0x800D09B8u)(0xBABE0180u);
    while (reinterpret_cast<uint32_t (*)(void)>(0x800D0980u)() != 0) {}
    reinterpret_cast<void (*)(uint32_t)>(0x800D09B8u)(next_command_list);
    while (reinterpret_cast<uint32_t (*)(void)>(0x800D0980u)() != 0) {}
    reinterpret_cast<void (*)(void)>(0x800CA0D8u)();                       // post-DSP bookkeeping (update voice positions from the DSP results)
    stamp(0x4A58);
    reinterpret_cast<void (*)(void)>(0x800CA7FCu)();                       // dispatch the frame callbacks and rotate the output buffers (b063)
    stamp(0x4A60);
    stamp(0x4A68);
    const uint32_t user_hook = U32(0x802613A0u - 0x7570u);                 // optional per-frame user hook
    if (user_hook != 0) reinterpret_cast<void (*)(void)>(user_hook)();
    stamp(0x4A70);
    // build the command list of the next frame into the rotating list buffers (0x280 bytes each)
    uint32_t &list_index = U32(0x802613A0u - 0x7588u);
    reinterpret_cast<void (*)(uint32_t, uint32_t)>(0x800CAA88u)(kBase + 0x780, kBase + list_index * 0x280);     // func_800CAA88 (b064)
    ++list_index;
    if (U32(0x802613A0u - 0x7558u) == 1) list_index %= 3;                  // three-way rotation in "triple buffered" mode ...
    else {
        list_index &= 1;                                                   // ... else ping-pong
        reinterpret_cast<void (*)(uint32_t, uint32_t)>(0x8009AA90u)(kBase + list_index * 0x280, 0x280);       // AI: give the DSP the new buffer (DMA)
    }
    stamp(0x4A78);
    U32(kBase + 0x4A80) = reinterpret_cast<uint32_t (*)(void)>(0x800CBE48u)();                                 // voices-in-use count for the profile record
    // publish the 56-byte profile record to the user's buffer if one is registered
    uint8_t *user_profile = reinterpret_cast<uint8_t *(*)(void)>(0x800CD000u)();
    if (user_profile != nullptr) for (int i = 0; i < 56; ++i) user_profile[i] = U8(kBase + 0x4A50 + i);
}
}
