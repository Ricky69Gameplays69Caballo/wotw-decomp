#include <stdint.h>

namespace {
constexpr uintptr_t kInactiveClock = 0xD8F00000u;

volatile float *audio_float(uintptr_t address) {
    return reinterpret_cast<volatile float *>(address);
}
}

// Reset one 0x8C-byte DSP voice record. A nonzero preserve flag retains the
// voice's channel-history pointer at +0x88.
extern "C" __attribute__((noinline)) void func_800C51CC(
    void *voiceRecord, uint32_t preserveHistory) {
    uint8_t *voice = static_cast<uint8_t *>(voiceRecord);
    *reinterpret_cast<uint32_t *>(voice + 0x00) = 0;
    *reinterpret_cast<uint32_t *>(voice + 0x84) = 0;
    if (preserveHistory == 0) {
        *reinterpret_cast<uint32_t *>(voice + 0x88) = 0;
    }
    for (uint32_t i = 0; i < 0x14; ++i) {
        voice[0x08 + i] = 0;
    }
    *reinterpret_cast<float *>(voice + 0x30) = *audio_float(0x800F98C0u);
    voice[0x81] = 0x7F;
    *reinterpret_cast<float *>(voice + 0x2C) = *audio_float(0x800F98BCu);
    *reinterpret_cast<uint32_t *>(voice + 0x50) = 0;
    *reinterpret_cast<uint32_t *>(voice + 0x74) = kInactiveClock;
    voice[0x80] = 0x40;
    *reinterpret_cast<float *>(voice + 0x24) = *audio_float(0x800F98C0u);
    *reinterpret_cast<float *>(voice + 0x28) = *audio_float(0x800F98C0u);
    *reinterpret_cast<uint32_t *>(voice + 0x34) = 0;
    *reinterpret_cast<uint32_t *>(voice + 0x5C) = kInactiveClock;
    *reinterpret_cast<uint32_t *>(voice + 0x68) = kInactiveClock;
}

// Stop both active music voices and clear the global voice handles.
extern "C" void func_800C1840(void) {
    uint8_t *audio = reinterpret_cast<uint8_t *>(0x80204970u);
    uint32_t voice0 = *reinterpret_cast<volatile uint32_t *>(audio + 0xB4);
    uint32_t voice1 = *reinterpret_cast<volatile uint32_t *>(audio + 0xB8);
    func_800C51CC(reinterpret_cast<void *>(voice0), 1);
    *reinterpret_cast<volatile uint32_t *>(audio + 0xB4) = 0;
    func_800C51CC(reinterpret_cast<void *>(voice1), 1);
    *reinterpret_cast<volatile uint32_t *>(audio + 4) = 0;
    *reinterpret_cast<volatile uint32_t *>(audio + 0xB8) = 0;
}

// Clear the music-engine runtime state after both voices have been stopped.
extern "C" void func_800C191C(void) {
    uint8_t *audio = reinterpret_cast<uint8_t *>(0x80204970u);
    constexpr uint32_t clearOffsets[] = {
        0x04, 0x08, 0x0C, 0x10, 0x14, 0x18, 0x1C, 0x20, 0x24,
        0xA4, 0xAC, 0xB0, 0xB4, 0xB8, 0xCC, 0xD0, 0xD4, 0xD8,
        0xDC, 0xE0, 0xE4, 0xE8,
    };
    for (uint32_t offset : clearOffsets) {
        *reinterpret_cast<volatile uint32_t *>(audio + offset) = 0;
    }
    *reinterpret_cast<volatile uint32_t *>(audio + 0xEC) = 0xFFFFFFFFu;
}
