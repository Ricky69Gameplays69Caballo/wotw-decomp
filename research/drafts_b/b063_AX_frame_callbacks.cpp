// UNVERIFIED draft. func_800CA7FC (0x800CA7FC, 572 B): per-audio-frame buffer rotation and user callback dispatch of the mixer.
#include "H_common.h"
extern "C" {

// State in the small-data area (r13-relative): triple-buffer indices and the user callback pointers.
//   -0x75B8 / -0x75B4 : index of the output buffer set for the main and the auxiliary chain   (0..2)
//   -0x75A8           : index of the buffer set handed to the callbacks   (0..2)
//   -0x75B0 / -0x75AC : ping-pong flags for the two DSP result areas (0/1)
//   -0x75D8 / -0x75D4 : main / auxiliary frame callback   -0x75D0 / -0x75CC : their user data   -0x7590 : mixer mode (2 = surround)
//   -0x75C8.. -0x75BC : cached output buffer pointers
#define SD(off) U32(0x802613A0u + (off))
static const uint32_t kBuffers = 0x80230000u - 0x6060u;      // output buffer arena: 3 sets of 0x780 bytes (+0x1680 for the auxiliary set)

void func_800CA7FC(void) {
    const uint32_t main_set = SD(-0x75B8), aux_set = SD(-0x75B4);
    SD(-0x75C8) = kBuffers + main_set * 0x780;                 // main chain, first buffer
    SD(-0x75C4) = kBuffers + aux_set * 0x780;
    SD(-0x75C0) = SD(-0x75C8) + 0x1680;                        // second half (aux sends)
    SD(-0x75BC) = SD(-0x75C4) + 0x1680;
    typedef void (*FrameCallback)(uint32_t *buffers, uint32_t user);
    const FrameCallback main_cb = reinterpret_cast<FrameCallback>(SD(-0x75D8));
    if (main_cb != nullptr) {
        const uint32_t base = kBuffers + SD(-0x75A8) * 0x780;
        uint32_t list[4];
        if (SD(-0x7590) == 2) {                                // surround mode: four buffers (L, R, rear L/R)
            list[0] = base; list[1] = base + 0x280; list[2] = base + 0x500; list[3] = base + 0x1B80;
            reinterpret_cast<void (*)(uint32_t, uint32_t)>(0x80089CF4u)(list[0], 0x780);        // DCInvalidateRange(L/R/Ls)
            reinterpret_cast<void (*)(uint32_t, uint32_t)>(0x80089CF4u)(list[3], 0x280);        // DCInvalidateRange(Rs)
            main_cb(list, SD(-0x75D0));
            reinterpret_cast<void (*)(uint32_t, uint32_t)>(0x80089D80u)(list[0], 0x780);        // DCFlushRangeNoSync
            reinterpret_cast<void (*)(uint32_t, uint32_t)>(0x80089D80u)(list[3], 0x280);
        } else {                                                // stereo: three buffers
            list[0] = base; list[1] = base + 0x280; list[2] = base + 0x500;
            reinterpret_cast<void (*)(uint32_t, uint32_t)>(0x80089CF4u)(list[0], 0x780);
            main_cb(list, SD(-0x75D0));
            reinterpret_cast<void (*)(uint32_t, uint32_t)>(0x80089D80u)(list[0], 0x780);
        }
    }
    const FrameCallback aux_cb = reinterpret_cast<FrameCallback>(SD(-0x75D4));
    if (aux_cb != nullptr && SD(-0x7590) != 2) {               // auxiliary chain is not available in surround mode
        const uint32_t base = kBuffers + SD(-0x75A8) * 0x780 + 0x1680;
        uint32_t list[3] = {base, base + 0x280, base + 0x500};
        reinterpret_cast<void (*)(uint32_t, uint32_t)>(0x80089CF4u)(list[0], 0x780);
        aux_cb(list, SD(-0x75CC));
        reinterpret_cast<void (*)(uint32_t, uint32_t)>(0x80089D80u)(list[0], 0x780);
    }
    // advance the rotation counters (mod 3 for the buffer sets, mod 2 for the ping-pong flags)
    SD(-0x75B8) = (SD(-0x75B8) + 1) % 3;
    SD(-0x75B4) = (SD(-0x75B4) + 1) % 3;
    SD(-0x75A8) = (SD(-0x75A8) + 1) % 3;
    SD(-0x75B0) = (SD(-0x75B0) + 1) & 1;
    SD(-0x75AC) = (SD(-0x75AC) + 1) & 1;
}
}
