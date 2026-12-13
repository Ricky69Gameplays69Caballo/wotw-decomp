#include <stdint.h>

namespace {
constexpr uintptr_t kAudioState = 0x80204970u;
constexpr uint32_t kBlockSize = 0x8000u;
}

// Return the useful prefix length of the current 0x8000-byte DSP input block.
// The DMA buffer alternates between the two global slots; a block containing
// no nonzero two-byte frame retains the DVD byte count supplied by the caller.
extern "C" uint32_t func_800C2244(uint32_t dvdByteCount) {
    const volatile uint32_t *audio =
        reinterpret_cast<const volatile uint32_t *>(kAudioState);
    const uint32_t activeSlot = audio[0xD0 / 4] != 0 ? 0u : 1u;
    const uint32_t buffer = audio[0xBC / 4 + activeSlot];
    const volatile uint8_t *bytes = reinterpret_cast<const volatile uint8_t *>(buffer);

    uint32_t offset = kBlockSize - 8;
    for (;;) {
        if (bytes[offset] != 0 && bytes[offset + 1] != 0) {
            return offset + 8;
        }
        if (offset <= 8) {
            break;
        }
        offset -= 8;
    }
    return dvdByteCount;
}
